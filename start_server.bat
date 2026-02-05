@echo off
REM SadTalker Backend Startup Script for Windows
REM Run this to start the backend server

setlocal enabledelayedexpansion

echo ============================================================
echo     SadTalker Lip Dubbing - Backend Startup Script
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [INFO] Python found
python --version
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [INFO] Virtual environment not found. Creating...
    python -m venv venv
    echo [INFO] Virtual environment created
    echo.
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install requirements
echo [INFO] Checking dependencies...
pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [INFO] Dependencies installed
echo.

REM Start the server
echo ============================================================
echo [INFO] Starting SadTalker Backend Server...
echo ============================================================
echo.
echo Server will run at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python run_server.py --host 0.0.0.0 --port 5000

pause
