@echo off
echo Starting Cost-Ops Enterprise Agent System...

echo Starting FastAPI Backend...
start "FastAPI Action Webhook" cmd /k "call venv\Scripts\activate && uvicorn backend.main:app --port 8000"

timeout /t 3 /nobreak > NUL

echo Starting Streamlit Flow...
start "Streamlit Admin Dashboard" cmd /k "call venv\Scripts\activate && streamlit run frontend\app.py"

echo Core systems initialized! You can close these terminal windows to gracefully shutdown the Agents.
