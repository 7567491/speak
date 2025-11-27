#!/bin/bash
# Backend API Startup Script

echo "Starting Competitor Analysis API..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Initialize database
echo "Initializing database..."
python3 init_db.py

# Start the API server
echo "Starting API server on port 38888..."
echo "API Documentation: http://localhost:38888/docs"
echo "=================================="
uvicorn main:app --host 0.0.0.0 --port 38888 --reload
