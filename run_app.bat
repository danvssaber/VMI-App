@echo off
REM Windows launcher script for Delivery Prediction App

echo ========================================
echo Delivery Prediction App
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo Starting application...
echo.
echo The app will open in your default web browser at:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

REM Run Streamlit
streamlit run app.py

pause
