@echo off
echo ===================================================
echo   VeriNews: Fake News Detection System Setup
echo ===================================================

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in system PATH.
    echo Please install Python 3.x and try again.
    pause
    exit /b 1
)

:: Set up virtual environment
if not exist venv (
    echo Creating virtual environment (venv)...
    python -m venv venv
)

:: Activate virtual environment
call venv\Scripts\activate

:: Install requirements
echo Installing packages (this might take a minute)...
python -m pip install --upgrade pip
pip install -r requirements.txt

:: Train models if not done yet
if not exist static\model_metrics.json (
    echo No trained model metrics found. Running training pipeline...
    python train_model.py
) else (
    echo Trained model metrics found. Skipping initial fit.
    echo If you want to retrain, run: python train_model.py
)

:: Start Flask Web Application
echo.
echo ===================================================
echo   Starting server at http://localhost:5000
echo ===================================================
python app.py

pause
