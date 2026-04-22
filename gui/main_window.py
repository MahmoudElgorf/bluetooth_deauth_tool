#!/usr/bin/env python3
"""
Bluetooth Deauthentication Tool - Main GUI Application
University Graduation Project - For Educational Purposes Only

A comprehensive Bluetooth security research tool with professional GUI interface
"""

import sys
import os
import threading
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.scanner import BluetoothScanner
from src.attacker import BluetoothAttacker
from src.utils import SystemChecker, AttackLogger

# Import GUI components
from gui.scanner_widget import ScannerWidget
from gui.attack_widget import AttackWidget
from gui.logs_widget import LogsWidget


class BluetoothLogo(QLabel):
    """Custom Bluetooth Logo Widget with Creative Design"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("""
            background-color: transparent;
            border: none;
        """)
        self.setLogo()
    
    def setLogo(self):
        """Generate and set the custom Bluetooth logo"""
        pixmap = QPixmap(100, 100)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw Bluetooth rune symbol
        painter.setPen(QPen(QColor(0, 102, 204), 4))
        painter.setBrush(Qt.NoBrush)
        
        # Bluetooth symbol path (simplified rune)
        path = QPainterPath()
        path.moveTo(30, 20)
        path.lineTo(70, 50)
        path.lineTo(30, 80)
        path.moveTo(70, 20)
        path.lineTo(30, 50)
        path.lineTo(70, 80)
        
        painter.drawPath(path)
        
        # Draw broken chain/link symbol underneath
        painter.setPen(QPen(QColor(255, 68, 0), 3))
        link_path = QPainterPath()
        link_path.moveTo(35, 85)
        link_path.lineTo(45, 92)
        link_path.lineTo(55, 85)
        link_path.lineTo(65, 92)
        painter.drawPath(link_path)
        
        # Add cross mark (deauth symbol)
        painter.setPen(QPen(QColor(255, 68, 0), 2))
        painter.drawLine(85, 10, 95, 20)
        painter.drawLine(95, 10, 85, 20)
        
        painter.end()
        
        self.setPixmap(pixmap)


class MainWindow(QMainWindow):
    """Main Application Window"""
    
    def __init__(self):
        super().__init__()
        self.scanner = None
        self.attacker = None
        self.logger = AttackLogger()
        self.initUI()
        self.check_system_requirements()
    
    def initUI(self):
        """Initialize the user interface"""
        self.setWindowTitle("BlueSnip - Bluetooth Deauthentication Research Tool")
        self.setMinimumSize(1000, 700)
        self.setWindowIcon(QIcon(os.path.join(os.path.dirname(__file__), 'resources', 'bluetooth_icon.ico')))
        
        # Apply stylesheet
        style_path = os.path.join(os.path.dirname(__file__), 'styles.qss')
        if os.path.exists(style_path):
            with open(style_path, 'r') as f:
                self.setStyleSheet(f.read())
        
        # Central widget
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Header with logo and title
        header_widget = self.create_header()
        main_layout.addWidget(header_widget)
        
        # Tab widget for different functionalities
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        
        # Create tabs
        self.scanner_tab = ScannerWidget(self)
        self.attack_tab = AttackWidget(self)
        self.logs_tab = LogsWidget(self)
        
        self.tab_widget.addTab(self.scanner_tab, "🔍 Scanner")
        self.tab_widget.addTab(self.attack_tab, "⚡ Attack")
        self.tab_widget.addTab(self.logs_tab, "📋 Logs")
        
        main_layout.addWidget(self.tab_widget)
        
        # Status bar
        self.statusBar().showMessage("Ready | Educational Purpose Only")
        
        # Connect signals
        self.connect_signals()
    
    def create_header(self):
        """Create the header section with logo and title"""
        header = QWidget()
        header.setObjectName("headerWidget")
        header.setFixedHeight(130)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(15, 10, 15, 10)
        
        # Logo
        logo = BluetoothLogo()
        layout.addWidget(logo)
        
        # Title and subtitle
        title_layout = QVBoxLayout()
        
        title = QLabel("BlueSnip")
        title.setObjectName("titleLabel")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: white;")
        
        subtitle = QLabel("Bluetooth Deauthentication Security Research Tool")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setStyleSheet("font-size: 14px; color: #AAD4FF;")
        
        version = QLabel("Version 1.0 | University Graduation Project")
        version.setStyleSheet("font-size: 10px; color: #6A9AD0;")
        
        warning = QLabel("⚠ FOR EDUCATIONAL USE ONLY - Authorized Laboratory Environment Required")
        warning.setStyleSheet("font-size: 11px; color: #FF8844; font-weight: bold; margin-top: 5px;")
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        title_layout.addWidget(version)
        title_layout.addWidget(warning)
        title_layout.addStretch()
        
        layout.addLayout(title_layout, 1)
        layout.addStretch()
        
        # System status indicators
        status_layout = QVBoxLayout()
        status_layout.setAlignment(Qt.AlignRight)
        
        self.bluetooth_status = QLabel("🔵 Bluetooth: Checking...")
        self.bluetooth_status.setStyleSheet("color: #AAD4FF; font-size: 11px;")
        
        self.root_status = QLabel("👑 Privileges: Checking...")
        self.root_status.setStyleSheet("color: #AAD4FF; font-size: 11px;")
        
        status_layout.addWidget(self.bluetooth_status)
        status_layout.addWidget(self.root_status)
        
        layout.addLayout(status_layout)
        
        return header
    
    def check_system_requirements(self):
        """Verify system requirements for tool operation"""
        # Check root privileges
        if SystemChecker.check_root():
            self.root_status.setText("👑 Privileges: ✓ Root")
            self.root_status.setStyleSheet("color: #44FF44; font-size: 11px;")
        else:
            self.root_status.setText("👑 Privileges: ✗ Not Root")
            self.root_status.setStyleSheet("color: #FF4444; font-size: 11px;")
            QMessageBox.warning(self, "Warning", 
                "Root privileges required. Please run with: sudo python3 main.py")
        
        # Check Bluetooth
        import subprocess
        result = subprocess.run("hciconfig hci0", shell=True, capture_output=True, text=True)
        if "No such device" in result.stderr:
            self.bluetooth_status.setText("🔵 Bluetooth: ✗ Not Found")
            self.bluetooth_status.setStyleSheet("color: #FF4444; font-size: 11px;")
            QMessageBox.critical(self, "Error", 
                "No Bluetooth adapter found. Please ensure Bluetooth hardware is available.")
        else:
            self.bluetooth_status.setText("🔵 Bluetooth: ✓ Ready")
            self.bluetooth_status.setStyleSheet("color: #44FF44; font-size: 11px;")
        
        # Check dependencies
        missing = SystemChecker.check_dependencies()
        if missing:
            msg = f"Missing dependencies: {', '.join(missing)}\nInstall with: sudo apt install bluez bluez-tools"
            QMessageBox.warning(self, "Dependencies Missing", msg)
    
    def connect_signals(self):
        """Connect signals between components"""
        # Connect scanner tab signals
        self.scanner_tab.devices_scanned.connect(self.on_devices_scanned)
        
        # Connect attack tab signals
        self.attack_tab.attack_started.connect(self.on_attack_started)
        self.attack_tab.attack_stopped.connect(self.on_attack_stopped)
    
    def on_devices_scanned(self, devices):
        """Handle device scan completion"""
        self.attack_tab.update_device_list(devices)
        self.statusBar().showMessage(f"Scan complete: {len(devices)} devices found")
    
    def on_attack_started(self, target, method, duration):
        """Handle attack start"""
        self.statusBar().showMessage(f"Attack in progress on {target['name']} - {method}")
        self.logger.log_attack_start(target, method, duration)
    
    def on_attack_stopped(self):
        """Handle attack stop"""
        self.statusBar().showMessage("Attack stopped")
    
    def closeEvent(self, event):
        """Handle application close"""
        if self.attacker and self.attacker.attack_running:
            reply = QMessageBox.question(self, 'Confirm Exit',
                "An attack is currently running. Stop and exit?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                self.attacker.stop_attack()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("BlueSnip")
    app.setApplicationDisplayName("Bluetooth Deauthentication Tool")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()