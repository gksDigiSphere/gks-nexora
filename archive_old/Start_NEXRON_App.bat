@echo off
cd /d "%~dp0"
start "NEXRON-MASTER" /MIN .\venv\Scripts\python.exe nexron_master.py
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8520/
start "" http://127.0.0.1:8520/ceo

