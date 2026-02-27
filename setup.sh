#!/bin/bash

echo "📊 Analytics & Claims Dashboard - Setup Script"
echo "=============================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

echo "✓ Python 3 found"

# Create .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env created"
fi

# Create venv
if [ ! -d venv ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate and install
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create directories
mkdir -p logs reports data migrations
echo "✓ Directories created"

echo ""
echo "✓ Setup complete!"
echo ""
echo "Next steps:"
echo "1. source venv/bin/activate"
echo "2. python run.py"
echo "3. Visit http://localhost:5002"
