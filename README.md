# AI Unit Test Mutation

**Un modèle d'IA écrit des tests unitaires Python. Le projet mesure s'ils sont vraiment bons.**

Le LLM génère des tests `pytest` pour un module Python. L'outil mesure ensuite leur qualité avec la **couverture de code** et le **mutation testing** (on introduit de petits bugs dans le code : un bon test doit les détecter). Les bugs non détectés (« mutants survivants ») sont renvoyés à l'IA pour qu'elle renforce ses tests, puis on compare **avant / après**.

En plus : localisation de défauts (Tarantula, Ochiai) comparée à une localisation proposée par l'IA (Top-N, EXAM).

```
 1. GÉNÉRER      →   2. EXÉCUTER        →   3. ÉVALUER             →   4. RENFORCER
 l'IA écrit          pytest isolé,           couverture +               les mutants survivants
 les tests           réparation/élagage      mutation score             retournent à l'IA
                     des tests invalides                                (retour à l'étape 2)
```

## Ce qu'il faut en entrée et en sortie

| Entrée | Sortie |
|---|---|
| Un ou plusieurs fichiers Python `.py` à tester | Les tests générés (`test_*.py`) |
| Un modèle d'IA (local ou API) | Mutation score et couverture, avant → après |
| | Liste des mutants survivants, rapport `REPORT.md`, `summary.csv`, graphique |

L'outil **n'écrit pas ton code** : il écrit les tests de ton code et mesure leur qualité. Il fonctionne uniquement sur du code **Python**.

---

## 1. Installation

Prérequis : **Python 3.10 ou plus** et **Git**.

**Windows (cmd)**
```bat
git clone https://github.com/dhiaroueg/ai-unit-test-mutation.git
cd ai-unit-test-mutation
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[all]"
python -m pytest -q
```

**Linux / macOS**
```bash
git clone https://github.com/dhiaroueg/ai-unit-test-mutation.git
cd ai-unit-test-mutation
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -e ".[all]"
python -m pytest -q
```

Si tout va bien, les tests affichent des points `.` sans erreur (56 tests).
Si `mutmut` pose problème sous Windows, utilise `pip install -e ".[openai,anthropic,report]"` : le moteur de mutation par défaut n'en a pas besoin.

> Active toujours l'environnement virtuel (`.venv\Scripts\activate`) dans chaque nouveau terminal : tu dois voir `(.venv)` au début de la ligne.

## 2. Lancer l'interface (le plus simple)

```bash
python -m aitestgen ui
```

Le navigateur s'ouvre sur `http://127.0.0.1:8765`. Sous Windows, tu peux aussi double-cliquer sur `scripts\run_ui.bat`.

L'interface te guide en 4 étapes :

1. **Modèle IA** : choisis ton modèle, teste la connexion.
2. **Code à tester** : choisis un module d'exemple ou envoie le tien.
3. **Lancer** : suis la progression en direct.
4. **Résultats** : scores avant/après, graphiques, mutants survivants, rapport.

Les onglets **Comparer** (plusieurs modèles) et **Localisation de défauts** complètent l'ensemble. L'interface écoute seulement sur ta machine (`127.0.0.1`).

## 3. Choisir le modèle d'IA

| Modèle | Coût | Installation | Remarque |
|---|---|---|---|
| **NVIDIA** (Nemotron 3 Ultra) | Gratuit (limites de débit) | Clé sur [build.nvidia.com](https://build.nvidia.com), `NVIDIA_API_KEY=nvapi-...` dans `.env` | Très gros modèle de raisonnement : plus lent, mais puissant. |
| **Ollama** (local) | Gratuit | [ollama.com](https://ollama.com) puis `ollama pull qwen2.5-coder:7b` | Recommandé : aucune clé, aucune limite, le code reste sur ton PC. Plus lent. |
| **Groq** | Offre gratuite limitée | Clé sur [console.groq.com](https://console.groq.com) | Rapide, mais limité à environ 8 000 tokens par minute sur `openai/gpt-oss-20b` : prévois des pauses. |
| **Mistral** | Payant à l'usage | Clé sur [console.mistral.ai](https://console.mistral.ai) | L'API demande d'activer le pay-as-you-go. |
| **OpenAI** | Payant | Clé API | Accepte aussi un serveur compatible (LM Studio, vLLM) via `OPENAI_BASE_URL`. |
| **Anthropic** | Payant | Clé API | Modèles Claude. |
| **Mock** | Gratuit | rien | Moteur de test hors-ligne, **ce n'est pas une IA**. Il sert à vérifier que l'outil fonctionne. |

> **Le moteur `mock` ne mesure pas la qualité d'une IA.** Pour de vrais résultats, utilise un vrai modèle.

### Configurer par fichier `.env` (facultatif)

Tu peux saisir ta clé directement dans l'interface. Pour ne pas la ressaisir, copie le modèle :

```bat
copy .env.example .env
```

Puis édite `.env` (exemple avec Ollama, sans clé) :

```
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5-coder:7b
OLLAMA_BASE_URL=http://localhost:11434
```

Ou avec Groq :

```
LLM_PROVIDER=groq
GROQ_API_KEY=ta_cle_ici
GROQ_MODEL=openai/gpt-oss-20b
```

## 4. Ligne de commande

```bash
# Test rapide, hors-ligne (moteur mock, pas une IA)
python -m aitestgen run --source examples/targets/string_utils.py --llm mock

# Vrai modèle, tous les modules d'exemple
python -m aitestgen run --all --llm ollama --model qwen2.5-coder:7b --iterations 3 --run-name qwen7b

# Évaluer des tests que tu as écrits toi-même
python -m aitestgen evaluate --source mon_module.py --tests tests/test_mon_module.py

# Localisation de défauts (Tarantula, Ochiai vs IA)
python -m aitestgen fl --source examples/targets/shopping_cart.py --tests <tests> --llm ollama

# Régénérer le rapport d'un run
python -m aitestgen report results/<nom_du_run>

# Comparer plusieurs runs
python scripts/compare_models.py results/run_a results/run_b
```

Les résultats sont écrits dans `results/<nom_du_run>/` : `REPORT.md`, `summary.csv`, `chart.png`, les tests de chaque itération et le journal des échanges avec l'IA (`llm_calls.jsonl`).

## 5. Sécurité : ne publie jamais une clé

- Les clés vont dans `.env`, qui est **ignoré par git**. Vérifie avec `git status` : `.env` ne doit pas apparaître.
- `.env.example` ne contient **aucune clé** et doit le rester.
- Si une clé a été collée dans un dépôt public, **révoque-la** immédiatement chez le fournisseur et crées-en une nouvelle.
- Sur une offre gratuite, certains fournisseurs peuvent utiliser tes requêtes pour entraîner leurs modèles : n'envoie pas de code confidentiel. Avec Ollama, rien ne quitte ton PC.

## 6. Dépannage

| Problème | Solution |
|---|---|
| `No module named pytest` ou `aitestgen` | L'environnement virtuel n'est pas actif : `.venv\Scripts\activate`, puis `python -m pip install -e ".[all]"` |
| L'interface montre une ancienne version | Arrête le serveur (Ctrl+C), relance `python -m aitestgen ui`, puis Ctrl+F5 dans le navigateur |
| `LLM : mock:...` alors que tu voulais un vrai modèle | `.env` n'existe pas (seul `.env.example` existe) ou `LLM_PROVIDER` est mal écrit |
| Erreur `401` | Clé refusée : vérifie-la, sans espace |
| Erreur `402` (Mistral) | L'API demande un abonnement pay-as-you-go : utilise Ollama ou Groq |
| Erreur `413` ou `429` (Groq) | Limite de tokens par minute : le programme réessaie et réduit la réponse tout seul ; pour les gros modules, préfère Ollama |
| Ollama injoignable | Lance l'application Ollama, ou `ollama serve` |
| Un run est très lent | Teste d'abord un seul module ; réduis `--iterations` ; avec Ollama, prends un modèle plus petit (`qwen2.5-coder:3b`) |

## 7. Structure du projet

```
src/aitestgen/
  cli.py               commandes run | evaluate | fl | report | ui
  pipeline.py          générer → valider/réparer → mesurer → renforcer
  prompts.py           prompts envoyés à l'IA
  runner.py            exécution isolée de pytest + couverture
  mutation/            moteur de mutation (7 opérateurs) et backend mutmut
  llm/                 clients NVIDIA, Ollama, Groq, Mistral, OpenAI, Anthropic, mock
  fault_localization/  SBFL (Tarantula, Ochiai), localisation IA, Top-N / EXAM
  ui/                  interface web locale (serveur Python + HTML/CSS/JS)
examples/targets/      4 modules d'exemple à tester
tests/                 tests de l'outil lui-même
docs/                  REFERENCE.md (détails) · ARCHITECTURE.md · RAPPORT.md · SOUTENANCE.md
results/sample_*/      exemples de sortie (moteur mock)
```

Pour les détails (moteurs de mutation, métriques, évaluation critique, utiliser ses propres modules), lis [`docs/REFERENCE.md`](docs/REFERENCE.md) et [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Licence

Projet pédagogique (3ᵉ année Génie Informatique). Les modules de `examples/targets/` sont fournis à titre d'exemple.
