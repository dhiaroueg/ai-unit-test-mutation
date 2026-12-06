# Référence détaillée – Tests unitaires Python générés par IA, évalués par mutation testing

> Documentation détaillée. Pour démarrer rapidement, voir le [README](../README.md).

> 3ᵉ année Génie Informatique – *Projets de test logiciel assistés par l'IA* – **Sujet 1**
> Génération de tests unitaires Python et évaluation par mutation testing (+ bonus : localisation de défauts)

Un modèle de langage génère des tests `pytest` pour des modules Python. La qualité de la suite est mesurée par la
**couverture** (lignes + branches) et par le **mutation score**. Les **mutants survivants** sont renvoyés à l'IA pour
renforcer la suite ; on compare couverture et mutation score **avant / après**. En bonus, des bugs injectés sont localisés
par des méthodes spectrales (**Tarantula, Ochiai**) puis comparés à une localisation proposée par l'IA (**Top-N, EXAM**).

```
 ┌────────────┐   ┌────────────────────┐   ┌──────────────────────────┐   ┌─────────────────────┐
 │ 1. GÉNÉRER │ → │ 2. EXÉCUTER        │ → │ 3. ÉVALUER               │ → │ 4. RENFORCER        │
 │ prompt →   │   │ pytest (isolé)     │   │ couverture + mutation    │   │ survivants → prompt │
 │ fichier    │   │ réparer / élaguer  │   │ taux d'erreurs, temps,   │   │ (retour à l'étape 2)│
 │ pytest     │   │ les tests invalides│   │ tokens                   │   │                     │
 └────────────┘   └────────────────────┘   └──────────────────────────┘   └─────────────────────┘
```

## Ce que contient le dépôt

```
src/aitestgen/
  cli.py                  commandes run | evaluate | fl | report
  pipeline.py             orchestrateur : générer → valider/réparer → mesurer → renforcer
  prompts.py              prompts des 4 rôles (generate, repair, improve, localize)
  runner.py               exécution isolée de pytest + couverture (ligne, branche, par test)
  pytest_plugin.py        plugin pytest : verdict + trace de chaque test (JSON)
  mutation/
    engine.py             moteur de mutation AST (7 opérateurs : AOR ROR LCR UOI CRP RVR SDL)
    runner.py             exécution parallèle des mutants, mutation score
    mutmut_backend.py     backend alternatif : mutmut ≥ 3 (--engine mutmut)
  llm/                    clients Anthropic, OpenAI(-compatible), Ollama (local) + moteur « mock »
  fault_localization/     BONUS : SBFL (Tarantula, Ochiai), localisation IA, Top-N / EXAM
  report.py               REPORT.md + summary.csv + chart.png
examples/targets/         4 modules à tester (string_utils, bank_account, shopping_cart, validators)
tests/                    56 tests de l'outil lui-même
docs/                     ARCHITECTURE.md · RAPPORT.md (gabarit du rapport) · SOUTENANCE.md (plan + démo)
results/sample_*/         exemple de sortie (moteur mock, voir l'avertissement ci-dessous)
scripts/compare_models.py compare plusieurs runs (modèles, prompts) dans un tableau
```

## Installation

Python ≥ 3.10 (testé en 3.13).

```bash
python -m venv .venv && source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -e ".[all]"            # noyau + hypothesis + mutmut + anthropic + openai + matplotlib
# ou, au minimum :  pip install -e .
python -m pytest                   # 56 tests de l'outil → doivent passer
```

## Démarrage rapide (hors-ligne, sans clé d'API)

```bash
python -m aitestgen run --source examples/targets/string_utils.py --llm mock
python -m aitestgen run --all --llm mock --iterations 3          # les 4 modules
```

Le dossier `results/<date>_mock/` contient `REPORT.md`, `summary.csv`, `chart.png`, les suites de tests de chaque
itération et le journal complet des échanges (`llm_calls.jsonl`).

> ⚠️ **Le moteur `mock` n'est pas un LLM.** C'est un générateur heuristique déterministe qui imite le protocole d'un
> LLM (mêmes rôles, mêmes formats) pour faire tourner et tester la chaîne d'outils sans réseau. Il simule même des
> hallucinations (`--mock-error-rate`) pour exercer la boucle de réparation. **Les chiffres qu'il produit ne
> mesurent pas la qualité d'une IA : pour vos résultats de projet, utilisez un vrai modèle.**

## Avec un vrai modèle

| Fournisseur | Installation | Configuration | Commande |
|---|---|---|---|
| Anthropic (Claude) | `pip install anthropic` | `export ANTHROPIC_API_KEY=...` | `--llm anthropic [--model claude-sonnet-5-5]` |
| OpenAI ou compatible | `pip install openai` | `export OPENAI_API_KEY=...` (+ `OPENAI_BASE_URL` pour LM Studio, vLLM…) | `--llm openai --model gpt-4.1` |
| Mistral (API, offre gratuite) | `pip install openai` | `MISTRAL_API_KEY=...` dans `.env` (clé : console.mistral.ai) | `--llm mistral [--model mistral-small-latest]` |
| Groq (API, offre gratuite limitée) | `pip install openai` | `GROQ_API_KEY=...` dans `.env` | `--llm groq` |
| Ollama (local, gratuit) | rien | `ollama serve` + `ollama pull qwen2.5-coder:7b` | `--llm ollama --model qwen2.5-coder:7b` |

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python -m aitestgen run --all --llm anthropic --iterations 3 --run-name claude
python -m aitestgen run --all --llm ollama --model qwen2.5-coder:7b --iterations 3 --run-name qwen7b
python scripts/compare_models.py results/claude results/qwen7b     # tableau comparatif
```

Le modèle par défaut peut aussi être fixé avec `AITESTGEN_MODEL`. Les clients API réels n'ont **pas pu être testés
contre les services en ligne dans l'environnement où le projet a été produit** (pas de clé) : au premier essai, vérifiez
`results/<run>/llm_calls.jsonl` ; en cas de souci de paramètre propre à un modèle (ex. `temperature`), voir
`src/aitestgen/llm/*_client.py` (≈ 60 lignes chacun).

## Interface web (AI Test Lab)

Une interface locale, sans dépendance supplémentaire, pilote tout le projet : choix du modèle d'IA
(Ollama, Groq, Mistral, OpenAI, Anthropic ou mock), test de connexion, choix du code, lancement avec progression
en direct, résultats (graphiques, mutants survivants, tests finaux, rapport), comparaison de runs et
localisation de défauts.

```bash
python -m aitestgen ui          # ouvre http://127.0.0.1:8765
```

Sous Windows : double-clic sur `scripts\run_ui.bat`. L'interface n'écoute que sur ta machine
(127.0.0.1) ; les clés d'API saisies restent en mémoire, sauf si tu cliques sur « Enregistrer dans .env ».

## Les commandes

```bash
# Pipeline complet
python -m aitestgen run --source mon_module.py [--src-root DOSSIER] --llm anthropic \
       --iterations 3 --max-repair 2 --target-score 0.95 --engine builtin|mutmut --workers 4 \
       [--use-hypothesis] [--seed 0] [--out results] [--run-name nom]

# Mesurer une suite de tests EXISTANTE (écrite à la main ou ailleurs) : couverture + mutation score + survivants
python -m aitestgen evaluate --source mon_module.py --tests tests/test_mon_module.py [--engine mutmut]

# BONUS – localisation de défauts : bugs injectés, Tarantula/Ochiai vs IA, Top-N et EXAM
python -m aitestgen fl --source examples/targets/shopping_cart.py \
       --tests results/<run>/shopping_cart/final/test_shopping_cart.py \
       --llm anthropic --max-bugs 15 --ai-mode both --tie-break average

# Régénérer le rapport d'un run
python -m aitestgen report results/<run>
```

## Comment ça marche

1. **Générer** – le module est envoyé au LLM (prompt `generate`) ; la réponse attendue est un fichier `pytest` dans un
   bloc de code (sortie structurée, extraite par `codeutil.extract_code`).
2. **Exécuter / valider** – la suite tourne dans un répertoire temporaire isolé. Si elle ne passe pas sur le code
   d'origine (erreur de syntaxe, valeur attendue halluciquée…), le LLM la **répare** (jusqu'à `--max-repair` fois) ;
   à défaut, les tests restants invalides sont **élagués** (un test faux est pire qu'un test absent). Le « taux
   d'échec au premier run » est la mesure directe des erreurs de l'IA.
3. **Évaluer** – couverture (lignes + branches, `coverage.py`) puis **mutation testing** : le module est muté (ex.
   `<` → `<=`, `+` → `-`, `return x` → `return None`…), la suite est lancée sur chaque mutant ; un mutant dont aucun
   test n'échoue **survit**. `mutation score = mutants tués ÷ mutants valides`.
4. **Renforcer** – les survivants (diff + contexte de code) sont envoyés au LLM (prompt `improve`) qui complète la
   suite. Une itération qui **dégrade** le mutation score est rejetée. La boucle s'arrête à `--iterations` ou dès que
   `--target-score` est atteint. Les survivants qui résistent à plusieurs tours sont de bons candidats **mutants
   équivalents** (à discuter dans le rapport).

### Deux moteurs de mutation

| | `builtin` (défaut) | `mutmut` |
|---|---|---|
| Portabilité | Windows / Linux / macOS | Linux / macOS / WSL (pas Windows natif) |
| Mutants | 7 opérateurs, 1 ligne chacun, numéros de ligne conservés | opérateurs mutmut (plus nombreux, ex. chaînes `"XX…XX"`) |
| Vitesse | 1 processus pytest par mutant, parallélisé | très rapide (instrumentation unique) |
| Usage | boucle de renforcement par défaut | comparaison / validation croisée |

Sur la même suite, les deux donnent des scores proches (86,9 % avec mutmut vs 88,2 % avec le moteur maison sur une même suite lors de nos essais) mais **pas identiques** :
les ensembles de mutants diffèrent. Comparez toujours « avant » et « après » avec le *même* moteur.

## Métriques produites

| Métrique | Où | Signification |
|---|---|---|
| Couverture lignes / branches | `REPORT.md` §1-2 | code exécuté (nécessaire, pas suffisant) |
| **Mutation score** avant → après | `REPORT.md` §1-2 | capacité des tests à *détecter* des défauts |
| Mutants survivants + diff | `REPORT.md` §4, `iterN/mutants.json` | ce que la suite ne vérifie pas |
| Taux d'échec au 1ᵉʳ run, réparations, tests élagués | `REPORT.md` §3 | fiabilité / hallucinations de l'IA |
| Appels, tokens, temps LLM | `REPORT.md` §3 | coût |
| Temps estimé gagné vs temps de correction | `REPORT.md` §3 | **hypothèses paramétrables** (`--manual-minutes-per-test`, `--manual-minutes-per-fix`) : remplacez-les par vos chronométrages |
| Top-1/3/5/10, rang moyen, **EXAM** | `FL_REPORT_*.md` | qualité de la localisation de défauts |

## Évaluation critique : ce qu'il faut regarder

- **Couverture ≠ qualité** : comparez couverture et mutation score ; une couverture de 100 % avec un mutation score
  médiocre est typique d'assertions faibles (`assert result is not None`).
- **Le problème de l'oracle** : l'IA déduit les valeurs attendues du code lu. Si le code contient un bug, elle risque de
  « valider » le bug. Les modules fournis sont corrects ; testez aussi un module volontairement bogué.
- **Mutants équivalents** : ne peuvent pas être tués ; le score maximal n'est donc pas toujours 100 %.
- **Reproductibilité** : un LLM est non déterministe (fixez `--temperature`, répétez 3 runs, donnez moyenne et écart-type).
- **Coût / temps** : tokens, secondes, nombre de réparations, comparés à une estimation honnête du temps manuel.

`docs/RAPPORT.md` est un gabarit de rapport déjà structuré autour de ces points ; `docs/SOUTENANCE.md` propose un
plan de présentation et un script de démonstration.

## Utiliser vos propres modules

```bash
python -m aitestgen run --source src/mon_paquet/service.py --src-root src --llm anthropic
```
`--src-root` est le dossier ajouté au `PYTHONPATH` (ici le module sera importé comme `mon_paquet.service`). Le code
source est copié dans un dossier temporaire à chaque exécution : gardez `--src-root` petit (pas de `.venv`, de données…).
Utilisez `# pragma: no mutate` en fin de ligne pour exclure une ligne de la mutation.

## Bonus : localisation de défauts

`aitestgen fl` : (1) retient comme « bugs » les mutants qui font échouer *une partie* de la suite de référence ;
(2) mesure la couverture **par test** ; (3) calcule les scores **Tarantula** et **Ochiai** de chaque ligne et le rang de
la ligne fautive ; (4) demande à l'IA une liste ordonnée de lignes suspectes (JSON validé) – seule, ou en mode
**hybride** avec l'indice Ochiai ; (5) compare par **Top-N** et **EXAM**. Pour utiliser un jeu de bugs réels
(**BugsInPy**), voir `docs/ARCHITECTURE.md` §6.

## Dépannage

| Symptôme | Piste |
|---|---|
| `ModuleNotFoundError: aitestgen` | `pip install -e .` ou préfixer par `PYTHONPATH=src` |
| `la suite ne passe pas sur le code d'origine` | normal pour une suite écrite à la main avec un bug ; lisez le message affiché |
| Mutation très lente | `--workers N`, réduire `--max-survivors`, vérifier qu'aucun test ne dort (`sleep`) ; `--mutant-timeout` |
| `mutmut` introuvable / erreur sous Windows | `pip install mutmut` et utiliser WSL, ou rester sur `--engine builtin` |
| Réponse du LLM sans code | consultez `llm_calls.jsonl` ; augmentez `max_output_tokens` (`config.py`) pour les modules longs |

## Licence et usage

Projet pédagogique. Les modules de `examples/targets/` sont fournis à titre d'exemple.
