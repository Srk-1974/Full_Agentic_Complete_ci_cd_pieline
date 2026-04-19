@echo off
setlocal
echo.
echo  ============================================================
echo   FULL PIPELINE SIMULATION -- Simulates a GitHub push
echo  ============================================================
echo.
echo  This sends a fake GitHub webhook to trigger the full pipeline:
echo   Git Push -> Build -> Test -> Docker -> Registry -> K8s Deploy
echo   (If deploy fails, Rollback Agent auto-reverts to baseline)
echo.
cd /d "%~dp0"
call venv\Scripts\activate.bat 2>nul || call ..\mvp_source_agent\venv\Scripts\activate.bat
echo  Sending webhook to http://localhost:8001/webhook ...
echo.
python simulate_webhook.py http://localhost:8001
echo.
pause
endlocal
