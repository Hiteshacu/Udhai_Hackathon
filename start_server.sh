# Quick Start Script for Linux/Mac
cd "$(dirname "$0")"

echo "========================================"
echo " Aadhaar Trends Analyzer - Quick Start"
echo "========================================"
echo ""

# Activate virtual environment
source venv/bin/activate

echo "Starting server on http://localhost:5000"
echo "Please wait while data loads (2-5 minutes on first run)..."
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the Flask server
python backend/app.py
