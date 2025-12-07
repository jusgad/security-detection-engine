#!/bin/bash
# Quick start script for Security Detection Engine

echo "========================================"
echo "Security Detection Engine - Quick Start"
echo "========================================"

# Check Python version
echo ""
echo "[1/5] Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "[2/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "[3/5] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[4/5] Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

echo "✓ Dependencies installed"

# Create necessary directories
echo ""
echo "[5/5] Creating directories..."
mkdir -p logs models_storage output

echo "✓ Directories created"

# Run basic example
echo ""
echo "========================================"
echo "Running basic example..."
echo "========================================"
echo ""

python examples/basic_usage.py

echo ""
echo "========================================"
echo "Quick start completed!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Check output/alerts.json for generated alerts"
echo "  2. Review logs/ for execution logs"
echo "  3. Explore models_storage/ for trained models"
echo "  4. Run advanced example: python examples/advanced_usage.py"
echo ""
echo "To activate the virtual environment later:"
echo "  source venv/bin/activate"
echo ""
