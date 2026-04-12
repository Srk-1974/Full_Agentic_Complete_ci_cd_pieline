@echo off
echo ==============================================================
echo Triggering cloud deployment at agentic-ci-cd.onrender.com
echo ==============================================================
echo.

curl -X POST "https://agentic-ci-cd.onrender.com/webhook" ^
     -H "Content-Type: application/json" ^
     -d "{\"ref\": \"refs/heads/main\", \"commits\": [{\"id\": \"abcd1234efgh5678\", \"message\": \"Render test commit!\", \"author\": {\"username\": \"client-demo\"}}]}"

echo.
echo.
echo Payload fired into the cloud! Tell your client to check their screen!
pause
