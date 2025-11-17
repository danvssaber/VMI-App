#!/bin/bash
# Mac/Linux setup script for Delivery Prediction App

echo "========================================"
echo "Delivery Prediction App - Setup"
echo "========================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "Python found!"
python3 --version
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not installed"
    echo "Please install pip3"
    exit 1
fi

echo "Installing required packages..."
echo "This may take a few minutes..."
echo ""

# Upgrade pip first
python3 -m pip install --upgrade pip

# Install requirements
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Installation failed"
    echo "Please check the error messages above"
    exit 1
fi

# Make run script executable
chmod +x run_app.sh

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To run the application:"
echo "  ./run_app.sh"
echo ""
echo "Or run directly with:"
echo "  streamlit run app.py"
echo ""
