@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment for PA Receiver...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: Python was not found. Install Python 3.11+ and check "Add Python to PATH".
        pause
        exit /b 1
    )
)

echo Installing/updating receiver packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
".venv\Scripts\pip.exe" install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install receiver dependencies.
    pause
    exit /b 1
)

echo Starting PA Receiver Agent (connecting to 192.168.1.250:8085)...
".venv\Scripts\python.exe" receiver_agent.py
pause
