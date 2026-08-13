@echo off
where py >nul 2>nul
if %errorlevel%==0 (set "PY_CMD=py -3") else (set "PY_CMD=python")
where python >nul 2>nul || where py >nul 2>nul || (echo Python is required & pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js/npm is required & pause & exit /b 1)
if not exist .venv %PY_CMD% -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt
start "Cyber Shield X Backend" cmd /k "call .venv\Scripts\activate.bat && uvicorn backend.app.main:app --reload --port 8000"
cd frontend
if not exist node_modules npm install
start "Cyber Shield X Frontend" cmd /k "npm run dev"
timeout /t 3 >nul
start http://localhost:5173
