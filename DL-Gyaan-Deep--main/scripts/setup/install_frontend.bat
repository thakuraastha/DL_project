@echo off
echo ============================================================================
echo विरासत (Virasat) - Frontend Installation
echo Indian Heritage Monument Recognition System
echo ============================================================================
echo.

echo Installing Node.js dependencies...
echo This may take 2-3 minutes.
echo.

cd frontend
call npm install

echo.
echo ============================================================================
echo Frontend installation complete!
echo ============================================================================
echo.

echo To start the development server, run:
echo   cd frontend
echo   npm run dev
echo.

pause
