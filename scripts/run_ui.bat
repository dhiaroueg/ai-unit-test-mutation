@echo off
REM Ouvre l'interface web AI Test Lab (http://127.0.0.1:8765)
cd /d "%~dp0.."
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python -m aitestgen ui
pause
