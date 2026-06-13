@echo off
REM Smart File Organizer - Windows Startup Script
REM This script sets up and runs the Smart File Organizer application

setlocal enabledelayedexpansion

echo =========================================================
echo   Smart File Organizer - Windows Launcher
echo =========================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [✓] Python found
echo.

REM Check if virtual environment exists
if exist "venv\" (
    echo [✓] Virtual environment found
    echo [*] Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo [*] Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo [*] Installing dependencies...
    pip install -q -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
    echo [✓] Dependencies installed
)

echo.
echo =========================================================
echo   Starting Smart File Organizer...
echo =========================================================
echo.

REM Run the application
python main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Application encountered an error
    echo Check logs/app.log for details
    pause
) else (
    echo.
    echo [✓] Application closed cleanly
)

endlocal
