#!/bin/bash

echo "======================================"
echo "Encrypted Chat Application Setup"
echo "======================================"
echo ""

echo "Installing Python dependencies..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "To start the server:"
echo "  python3 server.py"
echo ""
echo "To start a client (in another terminal):"
echo "  python3 client.py <username>"
echo ""
echo "Example:"
echo "  python3 client.py Alice"
echo ""
