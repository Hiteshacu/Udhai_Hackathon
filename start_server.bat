@echo off
echo ========================================
echo  Aadhaar Trends Analyzer - Quick Start
echo ========================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

echo Starting server on http://localhost:5000
echo Please wait while data loads (2-5 minutes on first run)...
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the Flask server
python backend\app.py

pause
