# Rapport de projet – Génération de tests unitaires Python par IA et évaluation par mutation testing

**Sujet 1** · 3ᵉ année Génie Informatique · Binôme/Équipe : `[NOMS]` · Date : `[DATE]`

> **Mode d'emploi du gabarit.** Les sections sont prêtes ; remplacez tout ce qui est entre `[crochets]` par *vos*
> résultats (copiés depuis `results/<run>/REPORT.md` et `summary.csv`) et vos analyses. Les passages en italique
> sont des consignes à supprimer. Longueur visée : 10–15 pages. **Ne copiez pas les résultats du moteur `mock`** :
> il valide l'outil, pas un modèle.

---

## 1. Introduction et objectifs

*Contexte : pourquoi tester avec une IA ? Quelle question de recherche ? Exemple :*
« Une suite de tests générée par un LLM, rassurante par sa couverture, détecte-t-elle réellement les défauts ?
Un retour d'information par mutants survivants améliore-t-il significativement le mutation score, et à quel coût
(erreurs de l'IA, temps de correction) ? »

Objectifs : (1) générer des tests unitaires `pytest` par LLM ; (2) mesurer couverture et mutation score ;
(3) boucler avec les mutants survivants ; (4) évaluer de façon critique ; (5) *(bonus)* comparer la localisation de
défauts SBFL et IA.

## 2. Cycle appliqué : Générer → Exécuter → Évaluer

*Insérer le schéma du README (ou le diagramme de `docs/ARCHITECTURE.md`) et décrire chaque étape en 3–4 phrases.*

| Étape | Ce que fait le projet | Fichier |
|---|---|---|
| Générer | prompt → un fichier `pytest` (sortie structurée) | `prompts.py`, `pipeline.py` |
| Exécuter | pytest isolé ; réparation LLM puis élagage des tests invalides | `runner.py`, `pipeline.py` |
| Évaluer | couverture lignes/branches ; mutation score ; taux d'échec ; temps ; tokens | `mutation/`, `report.py` |
| Renforcer | survivants (diff + contexte) → LLM → nouvelle suite ; rejet si le score baisse | `pipeline.py` |

## 3. Choix justifiés (outils, modèle, architecture)

### 3.1 Outils
| Besoin | Choix | Justification (à personnaliser) | Alternatives écartées |
|---|---|---|---|
| Tests | pytest | `[…]` | unittest |
| Couverture | coverage.py / pytest-cov | `[…]` | – |
| Mutation | `[builtin / mutmut / les deux]` | `[…]` | Cosmic Ray : `[raison]` |
| Propriétés | `[Hypothesis oui/non]` | `[…]` | – |

### 3.2 Modèle(s) de langage
`[Nom exact + version, cloud/local, température, taille de contexte, coût]`. Justification : `[…]`.
*Si plusieurs modèles : même protocole pour tous (mêmes modules, mêmes prompts, mêmes moteurs, N répétitions).*

### 3.3 Architecture d'IA
Agent unique piloté par un orchestrateur Python, sans framework, 3 rôles (generate / repair / improve).
Justification (reprendre `docs/ARCHITECTURE.md` §2) : `[adapter avec vos arguments : coût, traçabilité, oracles externes…]`.
Pourquoi pas multi-agents : `[…]`.

## 4. Protocole expérimental

| Élément | Valeur |
|---|---|
| Modules testés | `[string_utils, bank_account, shopping_cart, validators + vos modules]` (LOC, nb. de fonctions) |
| Commande exacte | `python -m aitestgen run --all --llm … --model … --iterations … --seed …` |
| Itérations de renforcement | `[K]` ; objectif de score `[…]` ; réparations max `[…]` |
| Répétitions | `[N]` runs par configuration (moyenne ± écart-type) |
| Machine | `[CPU / RAM / OS / Python]` |
| Versions | pytest `[…]`, coverage `[…]`, mutmut `[…]` |

## 5. Résultats

### 5.1 Avant / après renforcement
*Coller le tableau §1 de `REPORT.md` et le graphique `chart.png`.*

| Module | Cov. lignes (avant → après) | Cov. branches | **Mutation score** | Survivants |
|---|---|---|---|---|
| `[…]` | `[…]` | `[…]` | `[…]` | `[…]` |

**Lecture** : `[quels modules progressent le plus ? la couverture « mentait »-elle ? rendements décroissants entre itération 1 et 2 ?]`

### 5.2 Fiabilité de l'IA
| Métrique | Valeur |
|---|---|
| Taux d'échec des tests au premier run (hallucinations d'attendus, imports, exceptions) | `[…]` |
| Réparations nécessaires | `[…]` |
| Tests élagués (non réparables) | `[…]` |
| Itérations rejetées (score en baisse) | `[…]` |

*Classer 10 tests fautifs réels (tirés de `llm_calls.jsonl`) par type d'erreur : mauvaise valeur attendue, mauvais type
d'exception, argument inversé, import, test tautologique…*

### 5.3 Coût et temps
| Module | Appels | Tokens in/out | Temps LLM | Temps de correction | Estimation manuelle | Gain |
|---|---|---|---|---|---|---|
| `[…]` | `[…]` | `[…]` | `[…]` | `[…]` | `[…]` | `[…]` |

*Important : le « gain estimé » repose sur des hypothèses (4 min/test écrit à la main, 2 min/correction). **Mesurez les
vôtres** : chronométrez l'écriture manuelle de tests pour une fonction, puis comparez. Indiquez vos valeurs et refaites
le calcul avec `--manual-minutes-per-test` / `--manual-minutes-per-fix`.*

## 6. Évaluation critique

1. **Couverture vs mutation score** : `[exemple d'un module à couverture élevée mais score faible, avec le mutant survivant qui le prouve]`
2. **Que valent les survivants restants ?** Classer ceux de `REPORT.md` §4 : *équivalents*, *messages d'erreur non vérifiés*,
   *défauts d'arrondi*, *vrais manques*. `[tableau]`
3. **Problème de l'oracle** : `[l'IA a-t-elle validé un comportement douteux ? Test sur une variante bogueuse du module]`
4. **Variance** : `[écart entre les N répétitions]`
5. **Comparaison d'invites ou de modèles** *(optionnel)* : `[avec/sans consigne « bornes », avec/sans Hypothesis…]`
6. **Validité** : moteur de mutation, taille des modules, un seul langage, bugs injectés… (cf. `docs/ARCHITECTURE.md` §7).
7. **Verdict** : l'IA fait-elle gagner du temps *net* ? À quelles conditions ? `[…]`

## 7. Bonus – Localisation de défauts

Protocole : `[N bugs injectés, suite de référence = …, ex-aequo = …]`. Résultats (copier `FL_REPORT_*.md`) :

| Méthode | Top-1 | Top-3 | Top-5 | EXAM moyen |
|---|---|---|---|---|
| Tarantula | `[…]` | `[…]` | `[…]` | `[…]` |
| Ochiai | `[…]` | `[…]` | `[…]` | `[…]` |
| IA seule | `[…]` | `[…]` | `[…]` | `[…]` |
| IA + indice Ochiai | `[…]` | `[…]` | `[…]` | `[…]` |

Discussion : `[types de bugs où l'IA gagne/perd ; effet de l'ex-aequo ; coût en tokens vs SBFL gratuit ; hallucination de numéros de ligne…]`

## 8. Conclusion et perspectives
`[3 enseignements chiffrés ; limites ; pistes : multi-agents, mutants équivalents par IA, BugsInPy, modèles locaux plus gros…]`

## Annexes
- A. Prompts utilisés (`src/aitestgen/prompts.py`) et leurs justifications.
- B. Extraits de `llm_calls.jsonl` (un exemple de chaque rôle).
- C. Exemple de suite finale (`results/<run>/<module>/final/`).
- D. Commandes pour reproduire.
