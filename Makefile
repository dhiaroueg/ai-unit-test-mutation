# Raccourcis (Linux / macOS / WSL). Sous Windows : voir les commandes dans README.md
PY ?= python3
SRC = PYTHONPATH=src

.PHONY: install test demo demo-all fl clean

install:
	$(PY) -m pip install -e ".[all]"

test:                ## tests de l'outil lui-même
	$(PY) -m pytest

demo:                ## démo rapide hors-ligne (moteur mock) sur 1 module
	$(SRC) $(PY) -m aitestgen run --source examples/targets/string_utils.py --llm mock

demo-all:            ## démo hors-ligne sur les 4 modules d'exemple
	$(SRC) $(PY) -m aitestgen run --all --llm mock --iterations 3

claude:              ## vrai LLM (export ANTHROPIC_API_KEY=...)
	$(SRC) $(PY) -m aitestgen run --all --llm anthropic --iterations 3

fl:                  ## bonus : localisation de défauts (nécessite TESTS=chemin/vers/test_x.py)
	$(SRC) $(PY) -m aitestgen fl --source examples/targets/shopping_cart.py --tests $(TESTS) --llm mock

clean:
	find results -mindepth 1 -maxdepth 1 ! -name 'sample_*' -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov mutants build dist *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
