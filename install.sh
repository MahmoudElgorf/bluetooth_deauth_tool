#!/bin/bash
#===============================================================================
# Bluetooth Deauthentication Tool - Installation Script
# University Graduation Project
#===============================================================================

set -e

echo "================================================================================"
echo "  Bluetooth Deauthentication Tool - Installation Script"
echo "  University Graduation Project - For Educational Purposes Only"
echo "================================================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check for root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Error: Please run as root (sudo ./install.sh)${NC}"
    exit 1
fi

echo -e "${BLUE}[1/6] Updating package lists...${NC}"
apt update

echo -e "${BLUE}[2/6] Installing Bluetooth dependencies...${NC}"
apt install -y bluez bluez-tools python3 python3-pip

echo -e "${BLUE}[3/6] Installing Python dependencies...${NC}"
pip3 install --break-system-packages PyQt5 bleak pandas colorlog reportlab matplotlib psutil 2>/dev/null || \
pip3 install PyQt5 bleak pandas colorlog reportlab matplotlib psutil

echo -e "${BLUE}[4/6] Creating directories...${NC}"
mkdir -p logs reports
chmod 755 logs reports

echo -e "${BLUE}[5/6] Setting permissions...${NC}"
# Allow Bluetooth operations without password for the tool
echo "ALL ALL=(ALL) NOPASSWD: /usr/bin/hciconfig, /usr/bin/hcitool, /usr/bin/l2ping" > /etc/sudoers.d/bluetooth-tool

echo -e "${BLUE}[6/6] Verifying installation...${NC}"
# Check Bluetooth interface
if hciconfig hci0 &>/dev/null; then
    echo -e "${GREEN}✓ Bluetooth adapter detected (hci0)${NC}"
else
    echo -e "${YELLOW}⚠ No Bluetooth adapter found. Please ensure Bluetooth hardware is available.${NC}"
fi

# Check Python packages
python3 -c "import PyQt5" 2>/dev/null && echo -e "${GREEN}✓ PyQt5 installed${NC}" || echo -e "${RED}✗ PyQt5 missing${NC}"
python3 -c "import bleak" 2>/dev/null && echo -e "${GREEN}✓ bleak installed${NC}" || echo -e "${YELLOW}⚠ bleak missing (BLE support limited)${NC}"

echo ""
echo -e "${GREEN}================================================================================"
echo -e "  Installation Complete!"
echo -e "================================================================================"
echo ""
echo -e "To run the tool:"
echo -e "  ${YELLOW}sudo python3 main.py${NC}"
echo ""
echo -e "${RED}IMPORTANT: This tool is for EDUCATIONAL PURPOSES only.${NC}"
echo -e "${RED}Use only on devices you own or have explicit permission to test.${NC}"
echo ""