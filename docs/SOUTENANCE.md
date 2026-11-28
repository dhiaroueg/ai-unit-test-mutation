# Présentation et démonstration

Le sujet impose une **présentation + démonstration qui montrent aussi l'évaluation**. Plan proposé pour 15 min + questions.

## Plan (diapositives)

| # | Durée | Contenu |
|---|---|---|
| 1 | 1 min | Problème : « couverture 100 % » ne prouve rien. Question de recherche. |
| 2 | 2 min | Cycle Générer → Exécuter → Évaluer → Renforcer (schéma du README) |
| 3 | 2 min | Choix justifiés : outils, modèle, architecture (agent unique + oracles externes) |
| 4 | 1 min | Mutation testing en une image : un mutant `<` → `<=` qui survit à un test faible |
| 5 | **demo** 4 min | Démonstration en direct (voir script) |
| 6 | 2 min | Résultats avant/après (graphique `chart.png`) |
| 7 | 2 min | **Évaluation critique** : taux d'échec de l'IA, temps gagné vs correction, mutants équivalents |
| 8 | 1 min | Bonus : Tarantula / Ochiai vs IA (Top-N, EXAM) |
| 9 | 1 min | Limites, conclusion, perspectives |

## Script de démonstration (≈ 4 min, rejouable hors-ligne)

Avant la soutenance : lancer **un vrai run** (ex. `--run-name claude`) et garder aussi un run `mock` en secours si le
réseau tombe (`python -m aitestgen run --source examples/targets/shopping_cart.py --llm mock`).

1. **Montrer la cible** : ouvrir `examples/targets/shopping_cart.py` (remises, seuils, frais de port).
2. **Lancer** : `python -m aitestgen run --source examples/targets/shopping_cart.py --llm anthropic --iterations 2`
   (pendant que ça tourne, commenter les logs : *réparation*, *mutation score 51 % → …*).
3. **Montrer un mutant survivant** dans `results/<run>/shopping_cart/iter0/mutants.json` : par ex. `>= 50` → `> 50` que
   la première suite ne détecte pas ; puis le **test ajouté** à l'itération 1 qui le tue.
4. **Montrer l'évaluation** : `REPORT.md` (tableau avant/après, taux d'échec au 1ᵉʳ run, temps/tokens) et `llm_calls.jsonl`
   (un prompt `improve` avec les diffs de mutants).
5. **Bonus** : `python -m aitestgen fl --source … --tests …/final/test_shopping_cart.py --llm anthropic --max-bugs 8`
   puis `FL_REPORT_*.md` (Top-N, EXAM).

## Questions probables – préparer les réponses

- *Pourquoi un mutation score < 100 % ?* → mutants équivalents + assertions manquantes ; montrer un exemple de chaque.
- *Pourquoi ne pas faire confiance aux valeurs attendues de l'IA ?* → problème de l'oracle ; taux d'échec au 1ᵉʳ run.
- *Votre moteur de mutation est-il valide ?* → validation croisée avec mutmut (`--engine mutmut`), scores proches mais ≠.
- *L'IA fait-elle vraiment gagner du temps ?* → vos chronométrages manuels vs temps LLM + corrections.
- *Pourquoi un seul agent ?* → oracles objectifs, coût, traçabilité (`docs/ARCHITECTURE.md` §2).
- *Que se passe-t-il avec un modèle local ?* → comparaison `scripts/compare_models.py`.

## Checklist J-1

- [ ] `python -m pytest` passe sur la machine de démonstration.
- [ ] Un run réel terminé (dossier `results/`), un run `mock` de secours.
- [ ] Clé d'API chargée (`echo $ANTHROPIC_API_KEY | head -c 5`) ou Ollama démarré.
- [ ] Graphiques et tableaux copiés dans les diapositives (les chiffres du rapport = ceux de la démo).
- [ ] Hypothèses de temps (4 min/test, 2 min/correction) remplacées par vos mesures.
