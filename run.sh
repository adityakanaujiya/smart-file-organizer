#!/bin/bash

# Smart File Organizer - Unix/Linux/macOS Startup Script
# This script sets up and runs the Smart File Organizer application

echo "========================================================="
echo "  Smart File Organizer - Unix/Linux/macOS Launcher"
echo "========================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 is not installed"
    echo "Please install Python 3.8+ using your package manager:"
    echo "  macOS:   brew install python3"
    echo "  Ubuntu:  sudo apt-get install python3 python3-venv python3-pip"
    echo "  Fedora:  sudo dnf install python3 python3-venv python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "[✓] Python found: $PYTHON_VERSION"
echo ""

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "[✓] Virtual environment found"
    echo "[*] Activating virtual environment..."
    source venv/bin/activate
else
    echo "[*] Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "[*] Installing dependencies..."
    pip install -q -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install dependencies"
        exit 1
    fi
    echo "[✓] Dependencies installed"
fi

echo ""
echo "========================================================="
echo "  Starting Smart File Organizer..."
echo "========================================================="
echo ""

# Run the application
python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Application encountered an error"
    echo "Check logs/app.log for details"
    exit 1
else
    echo ""
    echo "[✓] Application closed cleanly"
fi
