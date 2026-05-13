@echo off
title Virasat Backend - FastAPI
color 0B
cd /d "%~dp0..\.."
echo Starting Virasat Backend on http://localhost:8000 ...
echo API Docs: http://localhost:8000/docs
echo.
python backend/app.py
pause
