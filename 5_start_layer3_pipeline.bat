@echo off
setlocal
echo.
echo  ============================================================
echo   LAYER 3  --  Full Agentic CI/CD Pipeline
echo   Commit -> Build -> Test -> Docker -> Registry -> K8s Deploy
echo                                             |
echo                                    [on failure]
echo                                             v
echo                              Auto-Rollback to Baseline
echo  ============================================================
echo.
echo  Opening dashboard in browser when server is ready...
echo  Dashboard:  http://localhost:8001
echo.

:: Install venv if needed
cd /d "%~dp0layer2_event_driven"
if not exist "venv\" (
    echo  Creating Python virtual environment...
    python -m venv venv
)

:: Install deps
call venv\Scripts\activate.bat
pip install -q -r requirements.txt 2>nul
if errorlevel 1 (
    echo  [!] pip failed. Trying with mvp_source_agent venv...
    call ..\mvp_source_agent\venv\Scripts\activate.bat
)

:: Start server in background then open browser
start /min "" cmd /c "cd /d %~dp0layer2_event_driven && call venv\Scripts\activate.bat && uvicorn main:app --reload --port 8001"

echo  Waiting for server to start...
timeout /t 4 /nobreak >nul

:: Open browser
start http://localhost:8001

echo.
echo  [OK] Dashboard opened at http://localhost:8001
echo  [OK] To trigger a simulated pipeline run: 2_trigger_simulation.bat
echo.
echo  Press any key to close this window (server keeps running in background)
pause >nul
endlocal
