@echo off
echo ========================================================
echo   Starting MedAI Unified FastAPI Backend Service...
echo ========================================================
cd /d "%~dp0"
set PYTHONPATH=%cd%\backend

if exist "%~dp0.venv\Scripts\python.exe" (
    echo Using Virtual Environment Python (.venv)...
    "%~dp0.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
) else (
    echo Using System Python...
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
)
pause
