@echo off
cd /d "%~dp0"
title TripGo Travel Platform
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required. Install Python from https://www.python.org/downloads/ and enable Add Python to PATH.
  pause
  exit /b 1
)
echo Starting TripGo... Keep this window open while using the app.
start "TripGo Browser" cmd /c "timeout /t 2 >nul & start http://localhost:8000"
python server.py
pause
