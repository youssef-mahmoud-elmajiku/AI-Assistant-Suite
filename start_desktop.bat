@echo off
echo ========================================================
echo   Launching MedAI Radiology & PACS Desktop Client...
echo ========================================================
cd /d "%~dp0"
set PYTHONPATH=%cd%\backend

if exist "%~dp0.venv\Scripts\python.exe" (
    echo Using Virtual Environment Python (.venv)...
    "%~dp0.venv\Scripts\python.exe" desktop-client\main.py
) else (
    echo Using System Python...
    python desktop-client\main.py
)
pause
