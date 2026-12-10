@echo off
rem Start the rating study (study-only mode) and open it in the browser.
rem Double-click this file, or run it from a terminal. Close the window to stop.
cd /d "%~dp0"
set STUDY_ONLY=1
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:8000/rate.html"
python -m uvicorn server.app:app --port 8000
