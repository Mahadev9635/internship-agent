@echo off
cd /d "%~dp0"
if not exist "venv" python -m venv venv
call venv\Scripts\pip.exe install -r requirements.txt
call venv\Scripts\playwright.exe install chromium
call venv\Scripts\streamlit.exe run app.py
pause
