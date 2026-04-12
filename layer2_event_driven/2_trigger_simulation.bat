@echo off
echo =======================================================
echo Triggering Simulated GitHub Webhook
echo =======================================================
cd /d "%~dp0"
call ..\mvp_source_agent\venv\Scripts\activate.bat
python simulate_webhook.py
pause
