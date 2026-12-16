@echo off
setlocal
cd /d "%~dp0"

set "STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "VBS_PATH=%STARTUP_DIR%\RMPH_Paging_Receiver.vbs"
set "TARGET_BAT=%~dp0setup_and_run.bat"

(
echo Set WshShell = CreateObject("WScript.Shell"^)
echo WshShell.CurrentDirectory = "%~dp0"
echo WshShell.Run """%~dp0.venv\Scripts\python.exe"" ""%~dp0receiver_agent.py""", 0, False
) > "%VBS_PATH%"

echo Installed silent startup launcher at:
echo   %VBS_PATH%
echo.
echo NOTE: Run setup_and_run.bat once first so .venv is created before rebooting.
pause
