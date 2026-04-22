#!/usr/bin/env python3
"""
Bluetooth Deauthentication Tool - Utilities Module
University Graduation Project - For Educational Purposes Only

Author: [Your Name]
Course: [Course Name]
University: [University Name]
Date: [Current Date]
"""

import os
import sys
import subprocess
import platform
from typing import Tuple, Optional
from datetime import datetime

class SystemChecker:
    """System requirements verification utility"""
    
    @staticmethod
    def check_os() -> bool:
        """Verify operating system compatibility"""
        system = platform.system().lower()
        if system != 'linux':
            print(f"[ERROR] This tool requires Linux. Detected: {system}")
            return False
        return True
    
    @staticmethod
    def check_root() -> bool:
        """Verify root privileges"""
        if os.geteuid() != 0:
            print("[ERROR] Root privileges required. Run with: sudo python3 main.py")
            return False
        return True
    
    @staticmethod
    def check_bluetooth_interface(interface: str = "hci0") -> Tuple[bool, str]:
        """Verify Bluetooth interface exists and is operational"""
        try:
            result = subprocess.run(
                f"hciconfig {interface}",
                shell=True,
                capture_output=True,
                text=True
            )
            if result.returncode != 0 or "No such device" in result.stderr:
                return False, f"Interface {interface} not found"
            
            if "DOWN" in result.stdout:
                # Attempt to bring interface up
                subprocess.run(f"sudo hciconfig {interface} up", shell=True)
                return True, f"Interface {interface} activated"
            
            return True, f"Interface {interface} ready"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def check_dependencies() -> list:
        """Verify required system tools are installed"""
        required_tools = ['hcitool', 'l2ping', 'hciconfig', 'hcidump']
        missing = []
        
        for tool in required_tools:
            result = subprocess.run(f"which {tool}", shell=True, capture_output=True)
            if result.returncode != 0:
                missing.append(tool)
        
        return missing


class AttackLogger:
    """Comprehensive logging system for all operations"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.current_log = None
        self._create_log_directory()
    
    def _create_log_directory(self):
        """Create logs directory if it doesn't exist"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def create_new_log(self) -> str:
        """Create a new log file with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_log = os.path.join(self.log_dir, f"attack_{timestamp}.log")
        return self.current_log
    
    def log_scan(self, devices: list):
        """Log discovered devices"""
        if not self.current_log:
            self.create_new_log()
        
        with open(self.current_log, 'a') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"SCAN RESULTS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"{'='*60}\n")
            for device in devices:
                f.write(f"MAC: {device['mac']} | Name: {device['name']} | Type: {device['type']}\n")
    
    def log_attack_start(self, target: dict, method: str, duration: int):
        """Log attack initiation"""
        if not self.current_log:
            self.create_new_log()
        
        with open(self.current_log, 'a') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"ATTACK INITIATED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Target MAC: {target['mac']}\n")
            f.write(f"Target Name: {target['name']}\n")
            f.write(f"Attack Method: {method}\n")
            f.write(f"Duration: {duration} seconds\n")
            f.write(f"{'='*60}\n")
    
    def log_attack_stop(self, success: bool, details: str = ""):
        """Log attack completion"""
        if self.current_log:
            with open(self.current_log, 'a') as f:
                f.write(f"ATTACK STOPPED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Success: {success}\n")
                if details:
                    f.write(f"Details: {details}\n")
                f.write(f"{'='*60}\n\n")