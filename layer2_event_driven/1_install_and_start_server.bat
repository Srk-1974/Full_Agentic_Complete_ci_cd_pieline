@echo off
setlocal
echo.
echo  ============================================================
echo   LAYER 3 FULL PIPELINE -- Agentic CI/CD (7-Agent Mode)
echo  ============================================================
echo.
echo  Pipeline Stages:
echo    [1] Commit Received
echo    [2] Build Agent
echo    [3] Test Agent
echo    [4] Docker Build Agent   (NEW)
echo    [5] Registry Push Agent  (NEW)
echo    [6] K8s Deploy Agent     (NEW)
echo    [7] Rollback Agent       (NEW - Baseline Recovery)
echo    [*] Brain Agent          (Diagnoses ALL failures)
echo.
echo  Step 1: Setting up Python venv ...
cd /d "%~dp0"
if not exist "venv\" (
    python -m venv venv
    echo  [OK] Virtual environment created.
) else (
    echo  [OK] Virtual environment already exists.
)

echo.
echo  Step 2: Installing dependencies ...
call venv\Scripts\activate.bat
pip install -q -r requirements.txt
echo  [OK] Dependencies installed.

echo.
echo  Step 3: Starting Full Pipeline Server on port 8001 ...
echo  Dashboard:  http://localhost:8001
echo  API Docs:   http://localhost:8001/docs
echo  Baseline:   http://localhost:8001/api/baseline
echo.
uvicorn main:app --reload --port 8001
pause
endlocal
