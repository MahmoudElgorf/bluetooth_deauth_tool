#!/usr/bin/env python3
"""
Bluetooth Attack Widget - Attack Execution Interface
"""

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import threading
import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from src.attacker import BluetoothAttacker


class AttackWidget(QWidget):
    """Widget for executing Bluetooth attacks"""
    
    attack_started = pyqtSignal(dict, str, int)
    attack_stopped = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.attacker = None
        self.attack_thread = None
        self.current_target = None
        self.initUI()
    
    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Target selection
        target_group = QGroupBox("Target Selection")
        target_layout = QVBoxLayout()
        
        self.target_combo = QComboBox()
        self.target_combo.setPlaceholderText("Select a target device (scan first)")
        self.target_combo.setEnabled(False)
        
        self.target_info_label = QLabel("No target selected")
        self.target_info_label.setStyleSheet("color: #888888; font-family: monospace;")
        
        target_layout.addWidget(QLabel("Device:"))
        target_layout.addWidget(self.target_combo)
        target_layout.addWidget(self.target_info_label)
        
        target_group.setLayout(target_layout)
        layout.addWidget(target_group)
        
        # Attack configuration
        config_group = QGroupBox("Attack Configuration")
        config_layout = QGridLayout()
        
        config_layout.addWidget(QLabel("Attack Method:"), 0, 0)
        self.method_combo = QComboBox()
        self.method_combo.addItems(["L2CAP Flood Attack", "Deauthentication Attack"])
        self.method_combo.setToolTip("L2CAP Flood is more effective for most devices")
        config_layout.addWidget(self.method_combo, 0, 1)
        
        config_layout.addWidget(QLabel("Packet Size (bytes):"), 1, 0)
        self.packet_size_spin = QSpinBox()
        self.packet_size_spin.setRange(50, 1000)
        self.packet_size_spin.setValue(600)
        self.packet_size_spin.setToolTip("Larger packets consume more target resources")
        config_layout.addWidget(self.packet_size_spin, 1, 1)
        
        config_layout.addWidget(QLabel("Concurrent Threads:"), 2, 0)
        self.threads_spin = QSpinBox()
        self.threads_spin.setRange(10, 500)
        self.threads_spin.setValue(200)
        self.threads_spin.setToolTip("More threads = more aggressive attack")
        config_layout.addWidget(self.threads_spin, 2, 1)
        
        config_layout.addWidget(QLabel("Duration (seconds):"), 3, 0)
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(5, 300)
        self.duration_spin.setValue(30)
        self.duration_spin.setSpecialValueText("Continuous")
        self.duration_spin.setToolTip("0 = Continuous (stop manually)")
        config_layout.addWidget(self.duration_spin, 3, 1)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # Attack control
        control_group = QGroupBox("Attack Control")
        control_layout = QHBoxLayout()
        
        self.start_button = QPushButton("▶ START ATTACK")
        self.start_button.setStyleSheet("background-color: #CC3300; font-size: 14px; font-weight: bold; padding: 12px;")
        self.start_button.clicked.connect(self.start_attack)
        self.start_button.setEnabled(False)
        
        self.stop_button = QPushButton("⏹ STOP ATTACK")
        self.stop_button.setStyleSheet("background-color: #333333; font-size: 14px; padding: 12px;")
        self.stop_button.clicked.connect(self.stop_attack)
        self.stop_button.setEnabled(False)
        
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # Attack status
        status_group = QGroupBox("Attack Status")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("⚪ Idle")
        self.status_label.setStyleSheet("font-size: 12px; font-weight: bold;")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        self.stats_label = QLabel("Packets sent: 0")
        self.stats_label.setStyleSheet("font-family: monospace; color: #AAD4FF;")
        
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.stats_label)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # Warning
        warning_label = QLabel(
            "⚠ WARNING: This tool is for EDUCATIONAL PURPOSES only.\n"
            "Use only on devices you own or have explicit permission to test.\n"
            "Unauthorized use may violate laws and university policies."
        )
        warning_label.setStyleSheet("background-color: #331100; color: #FF8844; padding: 10px; border-radius: 5px;")
        warning_label.setWordWrap(True)
        warning_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(warning_label)
        
        # Timer for status updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
    
    def update_device_list(self, devices):
        """Update the target selection combo box"""
        self.target_combo.clear()
        self.devices = devices
        
        for device in devices:
            display = f"{device['name']} ({device['mac']}) - {device['type']}"
            self.target_combo.addItem(display, device)
        
        self.target_combo.setEnabled(len(devices) > 0)
        self.start_button.setEnabled(len(devices) > 0)
        
        if len(devices) > 0:
            self.target_combo.setCurrentIndex(0)
            self.on_target_changed()
    
    def on_target_changed(self):
        """Handle target selection change"""
        idx = self.target_combo.currentIndex()
        if idx >= 0:
            device = self.target_combo.itemData(idx)
            self.current_target = device
            self.target_info_label.setText(
                f"MAC: {device['mac']} | Type: {device['type']}"
            )
            self.target_info_label.setStyleSheet("color: #00AAFF; font-family: monospace;")
    
    def start_attack(self):
        """Start the attack on selected target"""
        if not self.current_target:
            QMessageBox.warning(self, "No Target", "Please select a target device first")
            return
        
        # Confirm
        reply = QMessageBox.question(
            self, 
            "Confirm Attack",
            f"You are about to launch an attack on:\n\n"
            f"Device: {self.current_target['name']}\n"
            f"MAC: {self.current_target['mac']}\n\n"
            f"Attack Method: {self.method_combo.currentText()}\n"
            f"Duration: {self.duration_spin.value()} seconds\n\n"
            f"⚠ This should only be done in a controlled lab environment.\n"
            f"Proceed?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # Update UI
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.target_combo.setEnabled(False)
        self.method_combo.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 100)
        
        self.status_label.setText("🔴 ATTACK IN PROGRESS")
        self.status_label.setStyleSheet("color: #FF4444; font-weight: bold;")
        
        # Start attack in thread
        self.attack_thread = threading.Thread(target=self._attack_worker)
        self.attack_thread.daemon = True
        self.attack_thread.start()
        
        # Start update timer
        self.update_timer.start(500)
        
        # Emit signal
        method = self.method_combo.currentText()
        duration = self.duration_spin.value()
        self.attack_started.emit(self.current_target, method, duration)
    
    def _attack_worker(self):
        """Worker function for attack execution"""
        method = self.method_combo.currentText()
        target_mac = self.current_target['mac']
        duration = self.duration_spin.value()
        
        self.attacker = BluetoothAttacker()
        
        if "L2CAP" in method:
            packet_size = self.packet_size_spin.value()
            threads = self.threads_spin.value()
            
            self.attacker.execute_l2cap_flood(
                target_mac, 
                packet_size=packet_size, 
                threads=threads,
                duration=duration,
                progress_callback=self.update_progress
            )
        else:
            self.attacker.execute_deauth_attack(
                target_mac,
                duration=duration,
                progress_callback=self.update_progress
            )
        
        # Attack completed
        self.stop_attack()
    
    def update_progress(self, data):
        """Update attack progress (called from worker thread)"""
        self.attack_stats = data
    
    def update_status(self):
        """Update UI with current attack status (called by timer)"""
        if hasattr(self, 'attack_stats'):
            stats = self.attack_stats
            self.stats_label.setText(f"Packets sent: {stats.get('packets_sent', 0)}")
            
            if 'elapsed' in stats and self.duration_spin.value() > 0:
                progress = int((stats['elapsed'] / self.duration_spin.value()) * 100)
                self.progress_bar.setValue(min(progress, 100))
    
    def stop_attack(self):
        """Stop the ongoing attack"""
        if self.attacker:
            self.attacker.stop_attack()
        
        self.update_timer.stop()
        
        # Reset UI
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.target_combo.setEnabled(True)
        self.method_combo.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        self.status_label.setText("⚪ Idle")
        self.status_label.setStyleSheet("color: #888888;")
        
        self.attack_stopped.emit()
    
    def closeEvent(self, event):
        """Handle widget close"""
        if self.attacker and self.attacker.attack_running:
            self.attacker.stop_attack()
        event.accept()