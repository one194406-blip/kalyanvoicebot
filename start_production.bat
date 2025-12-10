@echo off
REM Production startup script for Windows

echo ==========================================
echo Starting Voice Bot in Production Mode
echo ==========================================

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and configure it.
    pause
    exit /b 1
)

REM Create necessary directories
if not exist pdfs mkdir pdfs
if not exist uploads mkdir uploads
if not exist static\audio mkdir static\audio
if not exist logs mkdir logs

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if waitress is installed
pip show waitress >nul 2>&1
if errorlevel 1 (
    echo Installing waitress...
    pip install waitress
)

echo.
echo Starting server on port 5000
echo ==========================================
echo.

REM Start the server with waitress (production WSGI server for Windows)
waitress-serve --host=0.0.0.0 --port=5000 --threads=8 server:app
