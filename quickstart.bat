@echo off
REM Quick start script for Security Detection Engine (Windows)

echo ========================================
echo Security Detection Engine - Quick Start
echo ========================================

REM Check Python version
echo.
echo [1/5] Checking Python version...
python --version

REM Create virtual environment
echo.
echo [2/5] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [4/5] Installing dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt

echo Dependencies installed

REM Create necessary directories
echo.
echo [5/5] Creating directories...
if not exist "logs" mkdir logs
if not exist "models_storage" mkdir models_storage
if not exist "output" mkdir output

echo Directories created

REM Run basic example
echo.
echo ========================================
echo Running basic example...
echo ========================================
echo.

python examples\basic_usage.py

echo.
echo ========================================
echo Quick start completed!
echo ========================================
echo.
echo Next steps:
echo   1. Check output\alerts.json for generated alerts
echo   2. Review logs\ for execution logs
echo   3. Explore models_storage\ for trained models
echo   4. Run advanced example: python examples\advanced_usage.py
echo.
echo To activate the virtual environment later:
echo   venv\Scripts\activate.bat
echo.

pause
