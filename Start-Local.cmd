@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Set up the Python environment with the Windows commands in docs\USER_GUIDE.md.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" app.py --open
if errorlevel 1 pause
