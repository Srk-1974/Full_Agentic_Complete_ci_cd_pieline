@echo off
echo =======================================================
echo Setting up Python Environment and Installing Dependencies
echo =======================================================
cd /d "%~dp0..\mvp_source_agent"
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo.
echo =======================================================
echo Starting Layer 2 Agentic Server...
echo =======================================================
cd /d "%~dp0"
uvicorn main:app --reload --port 8001
pause
