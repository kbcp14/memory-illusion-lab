@echo off
echo Starting Memory Illusion Lab...
echo.

cd /d "%~dp0\memory-illusion-lab"

echo [1/2] Starting Backend (FastAPI on port 8000)...
start "Memory Illusion Lab - Backend" cmd /k "cd backend && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

echo [2/2] Starting Frontend (Next.js on port 3000)...
start "Memory Illusion Lab - Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================================
echo Both servers have been launched!
echo - Web App:        http://localhost:3000
echo - Swagger API:    http://localhost:8000/docs
echo ========================================================
pause
