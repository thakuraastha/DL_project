@echo off
title Virasat - Indian Heritage Monument Recognition System
color 0A

echo.
echo ============================================================
echo   VIRASAT - Indian Heritage Monument Recognition System
echo   Jay Bhavani, Jay Eklingji, Jay Mewar
echo ============================================================
echo.

:: Navigate to project root (2 levels up from scripts/run/)
cd /d "%~dp0..\.."

echo [1/2] Starting Backend (FastAPI) on http://localhost:8000 ...
start "Virasat Backend" cmd /k "python backend/app.py"

echo Waiting for backend to initialize...
timeout /t 5 /nobreak > nul

echo [2/2] Starting Frontend (React) on http://localhost:3000 ...
start "Virasat Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ============================================================
echo   Both servers are starting!
echo   Backend  : http://localhost:8000
echo   Frontend : http://localhost:3000
echo   API Docs : http://localhost:8000/docs
echo ============================================================
echo.
echo Opening browser in 5 seconds...
timeout /t 5 /nobreak > nul
start http://localhost:3000

echo.
echo Press any key to exit this window (servers will keep running)
pause > nul
