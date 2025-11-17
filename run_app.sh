#!/bin/bash
# Mac/Linux launcher script for Delivery Prediction App

echo "========================================"
echo "Delivery Prediction App"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "Starting application..."
echo ""
echo "The app will open in your default web browser at:"
echo "http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

# Run Streamlit
streamlit run app.py
