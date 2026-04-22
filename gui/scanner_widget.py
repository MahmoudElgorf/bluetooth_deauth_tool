#!/usr/bin/env python3
"""
Bluetooth Scanner Widget - Device Discovery Interface
"""

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import threading
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from src.scanner import BluetoothScanner
from src.utils import SystemChecker


class ScannerWidget(QWidget):
    """Widget for Bluetooth device scanning"""
    
    devices_scanned = pyqtSignal(list)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scanner = None
        self.scanning = False
        self.initUI()
    
    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Control panel
        control_group = QGroupBox("Scan Controls")
        control_layout = QHBoxLayout()
        
        self.interface_combo = QComboBox()
        self.interface_combo.addItems(["hci0", "hci1"])
        self.interface_combo.setFixedWidth(100)
        
        self.scan_type_combo = QComboBox()
        self.scan_type_combo.addItems(["Full Scan (BR/EDR + BLE)", "Classic Only", "BLE Only"])
        
        self.scan_button = QPushButton("🔍 Start Scan")
        self.scan_button.clicked.connect(self.start_scan)
        self.scan_button.setFixedWidth(150)
        
        self.stop_button = QPushButton("⏹ Stop")
        self.stop_button.clicked.connect(self.stop_scan)
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("background-color: #CC3300;")
        
        self.refresh_button = QPushButton("⟳ Refresh")
        self.refresh_button.clicked.connect(self.refresh_scan)
        
        control_layout.addWidget(QLabel("Interface:"))
        control_layout.addWidget(self.interface_combo)
        control_layout.addSpacing(20)
        control_layout.addWidget(QLabel("Scan Type:"))
        control_layout.addWidget(self.scan_type_combo)
        control_layout.addStretch()
        control_layout.addWidget(self.scan_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.refresh_button)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Devices table
        table_group = QGroupBox("Discovered Devices")
        table_layout = QVBoxLayout()
        
        self.devices_table = QTableWidget()
        self.devices_table.setColumnCount(5)
        self.devices_table.setHorizontalHeaderLabels(["#", "MAC Address", "Device Name", "Type", "First Seen"])
        self.devices_table.setAlternatingRowColors(True)
        self.devices_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.devices_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.devices_table.horizontalHeader().setStretchLastSection(True)
        
        # Set column widths
        self.devices_table.setColumnWidth(0, 40)
        self.devices_table.setColumnWidth(1, 150)
        self.devices_table.setColumnWidth(2, 250)
        self.devices_table.setColumnWidth(3, 80)
        
        table_layout.addWidget(self.devices_table)
        
        # Statistics label
        self.stats_label = QLabel("No devices discovered")
        self.stats_label.setStyleSheet("color: #AAD4FF; padding: 5px;")
        table_layout.addWidget(self.stats_label)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # Export button
        export_layout = QHBoxLayout()
        export_layout.addStretch()
        self.export_button = QPushButton("📄 Export Results")
        self.export_button.clicked.connect(self.export_results)
        self.export_button.setEnabled(False)
        export_layout.addWidget(self.export_button)
        layout.addLayout(export_layout)
        
        # Store devices
        self.devices = []
    
    def start_scan(self):
        """Start Bluetooth device discovery"""
        self.scan_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate
        
        interface = self.interface_combo.currentText()
        
        self.scanner = BluetoothScanner(interface)
        
        # Run scan in separate thread
        self.scan_thread = threading.Thread(target=self._scan_worker)
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def _scan_worker(self):
        """Worker function for scanning"""
        scan_type = self.scan_type_combo.currentText()
        
        devices = []
        
        if scan_type in ["Full Scan (BR/EDR + BLE)", "Classic Only"]:
            classic_devices = self.scanner.classic_scan(timeout=10)
            devices.extend(classic_devices)
        
        if scan_type in ["Full Scan (BR/EDR + BLE)", "BLE Only"]:
            ble_devices = self.scanner.ble_scan(timeout=10)
            devices.extend(ble_devices)
        
        # Deduplicate
        seen = set()
        unique_devices = []
        for d in devices:
            if d['mac'] not in seen:
                seen.add(d['mac'])
                unique_devices.append(d)
        
        self.devices = unique_devices
        
        # Update UI
        self.update_device_table()
        
        # Emit signal
        self.devices_scanned.emit(self.devices)
        
        # Reset UI
        self.scan_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setVisible(False)
        self.export_button.setEnabled(len(self.devices) > 0)
    
    def update_device_table(self):
        """Update the devices table with discovered devices"""
        self.devices_table.setRowCount(len(self.devices))
        
        for i, device in enumerate(self.devices):
            # Number
            self.devices_table.setItem(i, 0, QTableWidgetItem(str(i+1)))
            
            # MAC Address
            mac_item = QTableWidgetItem(device['mac'])
            mac_item.setFont(QFont("Consolas", 10))
            self.devices_table.setItem(i, 1, mac_item)
            
            # Device Name
            self.devices_table.setItem(i, 2, QTableWidgetItem(device['name']))
            
            # Type
            type_item = QTableWidgetItem(device['type'])
            if device['type'] == 'BR/EDR':
                type_item.setForeground(QColor(0, 170, 255))
            else:
                type_item.setForeground(QColor(255, 170, 0))
            self.devices_table.setItem(i, 3, type_item)
            
            # First Seen
            self.devices_table.setItem(i, 4, QTableWidgetItem(device.get('first_seen', 'N/A')))
        
        # Update statistics
        classic_count = sum(1 for d in self.devices if d['type'] == 'BR/EDR')
        ble_count = sum(1 for d in self.devices if d['type'] == 'BLE')
        
        self.stats_label.setText(
            f"📊 Total: {len(self.devices)} devices | "
            f"Classic Bluetooth: {classic_count} | "
            f"BLE: {ble_count}"
        )
    
    def stop_scan(self):
        """Stop ongoing scan"""
        if self.scanner:
            self.scanner.stop_continuous_scan()
        self.scanning = False
        self.scan_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setVisible(False)
    
    def refresh_scan(self):
        """Refresh scan results"""
        self.start_scan()
    
    def export_results(self):
        """Export scan results to file"""
        if not self.devices:
            QMessageBox.warning(self, "No Data", "No devices to export")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Scan Results", 
            f"bluetooth_scan_{QDate.currentDate().toString('yyyyMMdd')}.csv",
            "CSV Files (*.csv);;Text Files (*.txt)"
        )
        
        if filename:
            import csv
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['MAC Address', 'Device Name', 'Type', 'First Seen'])
                for device in self.devices:
                    writer.writerow([
                        device['mac'],
                        device['name'],
                        device['type'],
                        device.get('first_seen', '')
                    ])
            
            QMessageBox.information(self, "Export Complete", f"Results saved to {filename}")
    
    def get_selected_device(self):
        """Get currently selected device from table"""
        selected = self.devices_table.selectedItems()
        if selected:
            row = selected[0].row()
            return self.devices[row]
        return None