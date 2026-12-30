@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON=.venv313\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo Set up the Python environment first. See Local setup in README.md.
    pause
    exit /b 1
)
echo CampusCycle API
echo Open http://127.0.0.1:8000/docs#/default/ask_ask_post after startup.
"%PYTHON%" -B -c "import json,urllib.request as u; spec=json.load(u.urlopen('http://127.0.0.1:8000/openapi.json', timeout=3)); raise SystemExit(0 if spec['info']['title']=='CampusCycle API' and '/ask' in spec['paths'] else 1)" 2>nul
if not errorlevel 1 (
    echo CampusCycle is already running. You can close this window.
    pause
    exit /b 0
)
echo Starting the server. Keep this window open. Press Ctrl+C to stop.
"%PYTHON%" -B -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000
if errorlevel 1 (
    echo The server stopped. Check the message above.
    pause
    exit /b 1
)
