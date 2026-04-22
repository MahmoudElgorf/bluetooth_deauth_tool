#!/usr/bin/env python3
"""
Bluetooth Deauthentication Tool - Main Entry Point
University Graduation Project - For Educational Purposes Only

A comprehensive Bluetooth security research tool for academic purposes.
Developed to demonstrate Bluetooth vulnerabilities in a controlled environment.

Author: [Your Name]
Course: [Course Name]
University: [University Name]
Date: [Current Date]
"""

import sys
import os
import subprocess


def check_environment():
    """Check execution environment"""
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher required")
        sys.exit(1)
    
    # Check for required system packages
    try:
        subprocess.run(["hciconfig", "--version"], capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("Error: BlueZ tools not found. Install with: sudo apt install bluez bluez-tools")
        sys.exit(1)
    
    # Check for root (warning only, GUI will handle)
    if os.geteuid() != 0:
        print("Warning: Root privileges recommended. Run with: sudo python3 main.py")


def main():
    """Main entry point"""
    # Add paths
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Check environment
    check_environment()
    
    # Import and run GUI
    from gui.main_window import main as gui_main
    gui_main()


if __name__ == "__main__":
    main()