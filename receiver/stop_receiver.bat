@echo off
setlocal
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*receiver_agent.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Stopped RMPH Paging Receiver background process (if running).
timeout /t 2 >nul
