@echo off
rem Demo graphique Othello (Streamlit) : double-cliquer sur ce fichier.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Environnement .venv introuvable : installez d'abord le projet ^(README, section Installation^).
  pause
  exit /b 1
)
echo Demo sur http://localhost:8501 - fermer cette fenetre pour l'arreter.
start "" cmd /c "timeout /t 4 /nobreak >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run src\app.py
pause
