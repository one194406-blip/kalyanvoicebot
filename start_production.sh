#!/bin/bash

# Production startup script for Linux/Mac

echo "=========================================="
echo "🚀 Starting Voice Bot in Production Mode"
echo "=========================================="

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ ERROR: .env file not found!"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if API key is set
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ ERROR: GOOGLE_API_KEY not set in .env file!"
    exit 1
fi

# Create necessary directories
mkdir -p pdfs uploads static/audio logs

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Check if gunicorn is installed
if ! command -v gunicorn &> /dev/null; then
    echo "📦 Installing gunicorn..."
    pip install gunicorn
fi

# Number of workers (2 * CPU cores + 1)
WORKERS=${WORKERS:-4}

# Port
PORT=${PORT:-5000}

echo ""
echo "✅ Starting server with $WORKERS workers on port $PORT"
echo "=========================================="
echo ""

# Start the server
gunicorn \
    --workers $WORKERS \
    --bind 0.0.0.0:$PORT \
    --timeout 120 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log \
    --log-level info \
    server:app
