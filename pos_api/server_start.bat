@echo off
REM ---------------------------
REM FastAPI Backend Start Script
REM ---------------------------

REM 1. Current folder me aao
cd /d "%~dp0"

REM 2. Virtual environment activate karo
if exist venv (
    call venv\Scripts\activate
) else (
    echo Virtual environment not found. Creating venv...
    python -m venv venv
    call venv\Scripts\activate
)

REM 3. Required dependencies install karo (agar missing ho)
pip install --upgrade pip
pip install fastapi uvicorn python-dotenv

REM 4. Backend run karo
echo Starting FastAPI backend...
python -m uvicorn pos_api.main:app --reload

pause
