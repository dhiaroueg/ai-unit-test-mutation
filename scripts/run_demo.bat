@echo off
REM Démo hors-ligne sous Windows (moteur mock). Prérequis : pip install -e .[all]
set PYTHONPATH=src
python -m aitestgen run --all --llm mock --iterations 3 --workers 2
