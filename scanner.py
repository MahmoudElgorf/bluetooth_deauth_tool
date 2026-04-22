#!/usr/bin/env python3
"""
Bluetooth Deauthentication Tool - Scanner Module
University Graduation Project - For Educational Purposes Only

Implements comprehensive Bluetooth device discovery using multiple scanning methods
"""

import subprocess
import re
import time
import threading
from typing import List, Dict, Optional
from datetime import datetime

class BluetoothScanner:
    """
    Advanced Bluetooth scanner with multiple discovery methods
    Supports both Classic Bluetooth (BR/EDR) and Bluetooth Low Energy (BLE)
    """
    
    def __init__(self, interface: str = "hci0"):
        self.interface = interface
        self.devices: List[Dict] = []
        self.scanning = False
        self.scan_thread = None
        
    def _run_command(self, cmd: str, timeout: int = 10) -> str:
        """Execute shell command with timeout"""
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            return ""
        except Exception as e:
            print(f"[Scanner] Command error: {e}")
            return ""
    
    def _parse_hcitool_scan(self, output: str) -> List[Dict]:
        """Parse hcitool scan output (Classic Bluetooth)"""
        devices = []
        lines = output.strip().split('\n')
        
        for line in lines:
            # Skip header line
            if "Scanning" in line or not line.strip():
                continue
            
            # Pattern: MAC Address followed by device name
            match = re.match(r'^\s*([0-9A-Fa-f:]{17})\s+(.+)$', line)
            if match:
                mac = match.group(1).upper()
                name = match.group(2).strip()
                devices.append({
                    'mac': mac,
                    'name': name if name else "Unknown Device",
                    'type': 'BR/EDR',
                    'rssi': None,
                    'first_seen': datetime.now().isoformat()
                })
        return devices
    
    def _parse_blescan(self, output: str) -> List[Dict]:
        """Parse BLE scan output"""
        devices = []
        lines = output.strip().split('\n')
        
        for line in lines:
            # BLE devices appear as: MAC Address Name
            if "LE Scan" in line or not line.strip():
                continue
            
            parts = line.split()
            if len(parts) >= 1:
                mac = parts[0]
                name = ' '.join(parts[1:]) if len(parts) > 1 else "BLE Device"
                devices.append({
                    'mac': mac.upper(),
                    'name': name,
                    'type': 'BLE',
                    'rssi': None,
                    'first_seen': datetime.now().isoformat()
                })
        return devices
    
    def classic_scan(self, timeout: int = 12) -> List[Dict]:
        """
        Perform Classic Bluetooth (BR/EDR) scan
        Discovers traditional Bluetooth devices like headphones, speakers, phones
        """
        print(f"[Scanner] Performing Classic Bluetooth scan on {self.interface}...")
        
        # First, ensure inquiry scan is enabled
        self._run_command(f"sudo hciconfig {self.interface} iscan")
        
        # Perform the scan
        cmd = f"sudo timeout {timeout} hcitool -i {self.interface} scan"
        output = self._run_command(cmd, timeout=timeout+2)
        
        devices = self._parse_hcitool_scan(output)
        print(f"[Scanner] Found {len(devices)} Classic Bluetooth devices")
        return devices
    
    def ble_scan(self, timeout: int = 12) -> List[Dict]:
        """
        Perform Bluetooth Low Energy (BLE) scan
        Discovers BLE devices like smartwatches, fitness trackers, beacons
        """
        print(f"[Scanner] Performing BLE scan on {self.interface}...")
        
        cmd = f"sudo timeout {timeout} hcitool -i {self.interface} lescan"
        output = self._run_command(cmd, timeout=timeout+2)
        
        devices = self._parse_blescan(output)
        print(f"[Scanner] Found {len(devices)} BLE devices")
        return devices
    
    def continuous_scan(self, callback=None, interval: int = 5):
        """
        Perform continuous scanning for real-time device discovery
        Useful for monitoring new devices appearing in range
        """
        def scan_loop():
            known_macs = set()
            
            while self.scanning:
                # Perform quick scan
                new_devices = self.classic_scan(timeout=4)
                new_devices += self.ble_scan(timeout=4)
                
                # Check for new devices
                for device in new_devices:
                    if device['mac'] not in known_macs:
                        known_macs.add(device['mac'])
                        device['first_seen'] = datetime.now().isoformat()
                        self.devices.append(device)
                        
                        if callback:
                            callback('new', device)
                
                time.sleep(interval)
        
        self.scanning = True
        self.scan_thread = threading.Thread(target=scan_loop)
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def stop_continuous_scan(self):
        """Stop continuous scanning"""
        self.scanning = False
        if self.scan_thread:
            self.scan_thread.join(timeout=2)
    
    def get_all_devices(self, refresh: bool = False) -> List[Dict]:
        """
        Get all discovered devices
        If refresh=True, performs a fresh scan
        """
        if refresh or not self.devices:
            self.devices = []
            classic = self.classic_scan()
            ble = self.ble_scan()
            
            # Merge and deduplicate by MAC address
            all_devices = classic + ble
            seen_macs = set()
            for device in all_devices:
                if device['mac'] not in seen_macs:
                    seen_macs.add(device['mac'])
                    self.devices.append(device)
        
        return self.devices
    
    def get_device_by_mac(self, mac: str) -> Optional[Dict]:
        """Find device by MAC address"""
        mac = mac.upper()
        for device in self.devices:
            if device['mac'] == mac:
                return device
        return None
    
    def get_statistics(self) -> Dict:
        """Get scanning statistics"""
        classic_count = sum(1 for d in self.devices if d['type'] == 'BR/EDR')
        ble_count = sum(1 for d in self.devices if d['type'] == 'BLE')
        
        return {
            'total_devices': len(self.devices),
            'classic_devices': classic_count,
            'ble_devices': ble_count,
            'last_scan': datetime.now().isoformat()
        }