#!/bin/bash
# Quick run script for Bluetooth Deauthentication Tool

echo "=========================================="
echo "  BlueSnip - Bluetooth Security Tool"
 echo "  University Graduation Project"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "⚠ Warning: Root privileges recommended"
    echo "Restarting with sudo..."
    sudo python3 main.py
    exit
fi

# Check Bluetooth
if ! hciconfig hci0 &>/dev/null; then
    echo "❌ Error: No Bluetooth adapter found"
    echo "Please ensure Bluetooth is enabled"
    exit 1
fi

# Run the tool
python3 main.py