@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo First-time setup needed. Running setup_and_run.bat...
    call setup_and_run.bat
    exit /b %errorlevel%
)

powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%~dp0.venv\Scripts\pythonw.exe' -ArgumentList 'receiver_agent.py' -WorkingDirectory '%~dp0' -WindowStyle Hidden"
echo RMPH Paging Receiver started silently in the background.
timeout /t 2 >nul
