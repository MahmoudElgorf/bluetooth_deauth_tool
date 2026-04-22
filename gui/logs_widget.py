#!/usr/bin/env python3
"""
Logs Widget - Attack Logs Display Interface
"""

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import os


class LogsWidget(QWidget):
    """Widget for displaying attack logs and reports"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
        self.load_logs()
    
    def initUI(self):
        layout = QVBoxLayout(self)
        
        # Control bar
        control_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("⟳ Refresh")
        self.refresh_button.clicked.connect(self.load_logs)
        
        self.export_button = QPushButton("📄 Export Report")
        self.export_button.clicked.connect(self.export_report)
        
        self.clear_button = QPushButton("🗑 Clear")
        self.clear_button.clicked.connect(self.clear_logs)
        
        control_layout.addWidget(self.refresh_button)
        control_layout.addWidget(self.export_button)
        control_layout.addWidget(self.clear_button)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
        # Log display
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 10))
        layout.addWidget(self.log_text)
    
    def load_logs(self):
        """Load logs from log directory"""
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        
        if not os.path.exists(log_dir):
            self.log_text.setText("No logs directory found. Run a scan or attack first.")
            return
        
        log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
        
        if not log_files:
            self.log_text.setText("No log files found.")
            return
        
        # Sort by modification time (newest first)
        log_files.sort(key=lambda f: os.path.getmtime(os.path.join(log_dir, f)), reverse=True)
        
        # Display all logs
        self.log_text.clear()
        
        for log_file in log_files:
            filepath = os.path.join(log_dir, log_file)
            with open(filepath, 'r') as f:
                content = f.read()
            
            self.log_text.append(f"\n{'='*70}")
            self.log_text.append(f"📁 LOG FILE: {log_file}")
            self.log_text.append(f"{'='*70}")
            self.log_text.append(content)
            self.log_text.append("\n")
    
    def export_report(self):
        """Export consolidated report"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Report",
            f"bluetooth_security_report_{QDate.currentDate().toString('yyyyMMdd')}.txt",
            "Text Files (*.txt);;PDF Files (*.pdf)"
        )
        
        if filename:
            log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
            
            with open(filename, 'w') as outfile:
                outfile.write("BLUETOOTH DEAUTHENTICATION TOOL - SECURITY REPORT\n")
                outfile.write("="*70 + "\n")
                outfile.write(f"Generated: {QDateTime.currentDateTime().toString()}\n")
                outfile.write("Purpose: Educational Research - University Graduation Project\n")
                outfile.write("="*70 + "\n\n")
                
                if os.path.exists(log_dir):
                    for log_file in os.listdir(log_dir):
                        if log_file.endswith('.log'):
                            filepath = os.path.join(log_dir, log_file)
                            with open(filepath, 'r') as infile:
                                outfile.write(f"\n--- {log_file} ---\n")
                                outfile.write(infile.read())
                                outfile.write("\n")
            
            QMessageBox.information(self, "Export Complete", f"Report saved to {filename}")
    
    def clear_logs(self):
        """Clear log display"""
        self.log_text.clear()