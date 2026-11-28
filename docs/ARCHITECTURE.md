# Architecture et choix techniques

## 1. Vue d'ensemble

```mermaid
flowchart LR
    S[module Python] --> G[LLM · rôle generate]
    G --> V{pytest isolé<br/>vert ?}
    V -- non --> R[LLM · rôle repair]
    R --> V
    V -- épuisé --> P[élagage des tests invalides]
    P --> E
    V -- oui --> E[couverture + mutation testing]
    E --> D{score ≥ objectif<br/>ou itérations épuisées ?}
    D -- non --> I[LLM · rôle improve<br/>reçoit les mutants survivants]
    I --> V
    D -- oui --> O[suite finale + REPORT.md]
```

Un **orchestrateur déterministe** (`pipeline.py`) pilote **un agent LLM** qui joue 3 rôles selon le prompt :
`generate`, `repair`, `improve` (+ `localize` pour le bonus). Chaque appel est journalisé dans `llm_calls.jsonl`.

## 2. Architecture d'IA : agent unique, sans framework

| Critère | Agent unique + boucle pilotée par du code (retenu) | Système multi-agents |
|---|---|---|
| Complexité | faible : 1 modèle, 3 prompts | agents, messages, protocole, framework |
| Traçabilité | 1 journal linéaire facile à citer dans le rapport | conversations entrelacées |
| Coût / latence | 1 appel par étape | multiplié par le nombre d'agents |
| Reproductibilité | contrôle fin (seed, température, ordre) | plus de sources de variance |
| Qualité | suffisante : le **vrai juge est externe** (pytest + mutants), pas un 2ᵉ LLM | utile si des rôles demandent des compétences différentes |

**Justification** : la qualité n'est pas évaluée par un agent « critique » mais par des **oracles objectifs** (exécution,
couverture, mutants). La boucle `générer → mesurer → renforcer` est donc déjà une architecture à retour d'information ;
ajouter des agents augmenterait le coût sans nouvelle source de vérité. Les règles de décision (accepter / rejeter une
itération, élaguer, arrêter) restent en Python : testables et déterministes.

**Pistes d'évolution** (à discuter) : un agent « relecteur » qui détecte les assertions tautologiques avant exécution ;
un agent spécialisé « mutants équivalents » ; ou un rôle `localize` séparé avec accès à des outils (lecture de fichiers).

## 3. Choix des outils

| Besoin | Outil retenu | Pourquoi / alternatives |
|---|---|---|
| Framework de test | **pytest** | standard Python, paramétrage (`parametrize`), plugins |
| Couverture | **coverage.py** via **pytest-cov** | lignes + branches ; *contextes dynamiques* → couverture **par test** (SBFL) |
| Mutation testing | **moteur AST maison** (défaut) + **mutmut ≥ 3** (option) | maison : portable (Windows), rapide, mutants lisibles à 1 ligne, numéros de ligne conservés → réinjectables dans un prompt. mutmut : référence de la communauté, validation croisée. *Cosmic Ray* non retenu (configuration plus lourde, base de session) |
| Tests par propriétés | **Hypothesis** (option `--use-hypothesis`) | profil déterministe injecté (`derandomize`, 40 exemples) ; désactivé par défaut car l'import ralentit chaque mutant |
| Bugs réels | **BugsInPy** (non intégré, voir §6) | bugs injectés par mutation à la place |
| CI | `python -m pytest` suffit (voir §8) | aucune dépendance réseau avec `--llm mock` |

## 4. Choix du modèle

Le modèle est un **paramètre d'expérience** (`--llm`, `--model`), pas une constante. Recommandation pour le projet :
comparer au moins un modèle cloud de grande taille et un modèle local (Ollama, 7B de code) avec **les mêmes** modules,
prompts et moteur de mutation, 3 répétitions chacun (`scripts/compare_models.py`). Température par défaut 0,2 :
on veut des tests justes et stables, pas de la créativité.

## 5. Détails d'implémentation

### 5.1 Exécution isolée (`runner.py`)
Chaque exécution copie le code source et la suite dans un dossier temporaire **hors du projet**, avec son propre
`pytest.ini` (`-c`), `PYTHONDONTWRITEBYTECODE=1` (pas de `.pyc` périmé entre deux mutants) et
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (démarrage ≈ 5× plus rapide ; on charge explicitement `pytest_cov` et notre plugin).
Conséquences : un mutant est la *seule* version importable ; plusieurs mutants tournent en parallèle sans conflit.

### 5.2 Moteur de mutation (`mutation/engine.py`)
Transformation **textuelle** guidée par les positions de l'AST (pas de `ast.unparse` : formatage et lignes intacts).

| Opérateur | Exemple | | Opérateur | Exemple |
|---|---|---|---|---|
| AOR arithmétique | `a + b` → `a - b` | | CRP constante | `18` → `19`, `True` → `False`, `"x"` → `("XX"+"x"+"XX")` |
| ROR relationnel | `<` → `<=`, `>=` ; `in` → `not in` | | RVR valeur de retour | `return x` → `return None` |
| LCR logique | `and` ↔ `or` | | SDL suppression | `x = f()` → `pass` |
| UOI négation | `not x` → `x` | | | |

Exclusions : docstrings, f-strings, annotations, bloc `if __name__ == "__main__"`, lignes `# pragma: no mutate`,
mutants non compilables (« mort-nés »). **Verdict d'un mutant** : tué (≥ 1 test échoue, y compris échec d'import) ;
survivant (tous les tests passent) ; timeout (compté « détecté » comme la plupart des outils) ; erreur (aucun test collecté).
`mutation score = (tués + timeouts) ÷ (tués + timeouts + survivants)`.

### 5.3 Pilotage de la boucle (`pipeline.py`)
- **Réparation** : sur échec (syntaxe, collecte, assertions), le LLM reçoit suite + messages pytest, jusqu'à `--max-repair` fois.
  Au-delà, les tests invalides sont **élagués** (`prune_tests`, édition par lignes, formatage préservé) : on ne garde jamais une assertion fausse.
- **Sélection des survivants** envoyés au LLM : tourniquet entre fonctions (couvrir tout le module), plafonné à
  `--max-survivors` pour borner la taille du prompt ; chaque survivant = diff + code environnant numéroté.
- **Garde-fou** : une itération qui fait *baisser* le mutation score est rejetée ; la suite précédente est conservée.
- **Mutants récalcitrants** : un survivant déjà ciblé reste marqué `retargeted` ; le prompt autorise l'IA à le déclarer
  équivalent par un commentaire plutôt que d'écrire un test faux.

### 5.4 Prompts (`prompts.py`)
Principes : sortie **structurée** (un seul bloc `python` ; JSON pour la localisation), valeurs attendues *dérivées du
code et des docstrings* avec consigne de double vérification, assertions exactes et vérification d'état, bornes et
exceptions (`pytest.raises(match=…)`), déterminisme, aucun mock du module testé. Les prompts sont en anglais
(meilleure performance des modèles sur le code) ; le reste du projet est en français.

### 5.5 Le moteur `mock`
Un générateur heuristique déterministe (analyse AST + exécution du module cible pour obtenir des valeurs attendues) qui
imite le protocole d'un LLM. Il sert à (a) tester la chaîne d'outils, (b) démontrer sans réseau, (c) la CI.
Il **n'a aucune valeur d'évaluation d'IA** et exécute le module cible dans le processus courant (code de confiance uniquement).

## 6. Localisation de défauts (bonus)

**SBFL** : pour chaque ligne, `ef/ep` = nombre de tests échoués/réussis qui l'exécutent, `nf/np` ceux qui ne l'exécutent pas.

- Tarantula = (ef/F) ÷ (ef/F + ep/P)  —  Ochiai = ef ÷ √(F·(ef+ep)), avec F = nombre d'échecs, P = nombre de succès.

**Données** : `coverage.py` avec `--cov-context=test` donne, pour chaque ligne, la liste des tests qui l'exécutent
(le contexte vide = code exécuté à l'import = *tous* les tests). Les verdicts viennent du plugin pytest. La
correspondance contextes ↔ identifiants de tests est vérifiée par `tests/test_runner_and_mutation.py`.

**Bugs injectés** : mutants qui font échouer au moins un test mais pas tous, choisis en alternant les opérateurs.
**IA** : prompt `localize` → JSON `{"suspects":[{"line":…}]}` validé (lignes entières, dans le fichier, sans doublon,
10 max). Mode *hybride* : l'IA voit aussi les 10 lignes les plus suspectes selon Ochiai.

**Métriques** : *Top-N* = bug dans les N premières lignes ; *EXAM* = rang ÷ nombre de lignes exécutables (↓ mieux) ;
les ex-aequo sont traités par `--tie-break` (`average` par défaut, `worst` = pessimiste, `best` = optimiste) — **toujours
indiquer ce choix** dans le rapport, il change fortement les résultats SBFL.

**Brancher BugsInPy** (non fourni : exige un checkout réseau et un environnement par projet) : pour chaque bug, obtenir
la version bogueuse, les tests (dont les tests échouants) et les lignes fautives (lignes supprimées/modifiées par le
patch de correction). Il suffit alors de remplacer la boucle « mutants candidats » de
`fault_localization/experiment.py::run_fl_experiment` par la lecture de ces triplets : tout le reste (spectre, SBFL,
IA, métriques, rapport) est inchangé.

## 7. Limites et menaces à la validité

- **Bugs mutants ≠ bugs réels** : une seule ligne, détectables par construction ; le SBFL y est avantagé.
- **Mutants équivalents** non détectés automatiquement ; le score plafonne sous 100 %.
- **Oracle** : les attendus sont déduits d'un code supposé correct.
- **Variance LLM** : répéter les runs ; ne pas conclure sur un seul tirage.
- **Moteur maison ≠ mutmut** : opérateurs différents → scores différents ; comparer à moteur constant.
- **Taille** : les prompts incluent le module entier ; au-delà de quelques centaines de lignes, découper par classe.
- **Sécurité** : les tests générés sont du code arbitraire exécuté sur votre machine (sous-processus, sans bac à sable).
  Sur du code non fiable, lancez l'outil dans un conteneur/VM.

## 8. Intégration continue (suggestion)

```yaml
# .github/workflows/ci.yml
name: ci
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e ".[all]"
      - run: python -m pytest                                   # tests de l'outil
      - run: python -m aitestgen run --all --llm mock --iterations 2   # chaîne complète hors-ligne
      - uses: actions/upload-artifact@v4
        with: { name: results, path: results/ }
```
