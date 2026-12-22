@echo off
title Smart Campus - College Information Portal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment and installing packages...
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
)
start "" http://127.0.0.1:5000
.venv\Scripts\python.exe run.py
pause
