@echo off
REM Creates the .venv folder and installs everything except the AI voices.
cd /d "%~dp0"
if not exist .venv (py -3.12 -m venv .venv || python -m venv .venv) || exit /b 1
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
if not exist .env copy .env.example .env >nul
where ffmpeg >nul 2>nul || echo NOTE: ffmpeg is missing. Install it with:  winget install Gyan.FFmpeg
echo.
echo Ready. Try the demo:  run.bat preview 0 --silent
