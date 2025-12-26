#!/bin/bash
# Quick Start Script for Encrypted Chat Application
# Run this script to set up and start the application

echo "========================================"
echo "Encrypted Chat Application - Quick Start"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python detected: $(python3 --version)"
echo ""

# Create logs directory
echo "Creating logs directory..."
mkdir -p logs
echo "✓ Logs directory ready"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Show how to use
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To start the application:"
echo ""
echo "1. Start the server (Terminal 1):"
echo "   python server.py"
echo ""
echo "2. Start clients in separate terminals:"
echo "   python client.py alice"
echo "   python client.py bob"
echo "   python client.py charlie"
echo ""
echo "3. View chat logs:"
echo "   python message_viewer.py all"
echo "   python message_viewer.py stats"
echo "   python message_viewer.py user alice"
echo ""
echo "4. Run tests:"
echo "   python tests.py"
echo ""
echo "========================================"
echo "For more information, see README.md"
echo "========================================"
