@echo off
setlocal
cd /d "%~dp0"

echo Starting RMPH FastAPI Paging Server on http://0.0.0.0:8085 ...
echo Audio root: E:\PAGING
echo Target PA Receiver: 192.168.1.39
echo.
".venv\Scripts\python.exe" -m uvicorn server.main:app --host 0.0.0.0 --port 8085
pause
