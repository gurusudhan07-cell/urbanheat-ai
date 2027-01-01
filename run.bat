@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt
if not exist data\real.json python backend\fetch_real_data.py
start "" http://127.0.0.1:8000/
python -m uvicorn main:app --app-dir backend
pause
