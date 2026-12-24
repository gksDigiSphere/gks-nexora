@echo off
start "" /B python "C:\Users\gksga\OneDrive\Desktop\GKS Industries\backend\gks_crm.py"
start "" /B python "C:\Users\gksga\OneDrive\Desktop\GKS Industries\backend\gks_marketing.py"
start "" /B python "C:\Users\gksga\OneDrive\Desktop\GKS Industries\backend\gks_quant.py"
start "" /B python "C:\Users\gksga\OneDrive\Desktop\GKS Industries\backend\gks_cloud.py"
cd /d "%~dp0"
start "" http://127.0.0
.\venv\Scripts\python.exe nexora_app.py
