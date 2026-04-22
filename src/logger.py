#!/usr/bin/env python3
"""
Bluetooth Deauthentication Tool - Attack Logging Module
University Graduation Project - For Educational Purposes Only

Provides comprehensive logging functionality for all operations including:
- Scan results logging
- Attack initiation and completion logs
- System status logging
- Report generation
"""

import os
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum


class LogLevel(Enum):
    """Log severity levels"""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    DEBUG = "DEBUG"
    ATTACK = "ATTACK"
    SCAN = "SCAN"


@dataclass
class LogEntry:
    """Data structure for individual log entries"""
    timestamp: str
    level: str
    module: str
    message: str
    details: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert log entry to dictionary"""
        return {
            'timestamp': self.timestamp,
            'level': self.level,
            'module': self.module,
            'message': self.message,
            'details': self.details or {}
        }
    
    def to_string(self) -> str:
        """Format log entry as string"""
        base = f"[{self.timestamp}] [{self.level}] [{self.module}] {self.message}"
        if self.details:
            base += f" | {json.dumps(self.details)}"
        return base


class AttackLogger:
    """
    Comprehensive logging system for Bluetooth Deauthentication Tool
    Handles all logging operations including file I/O, console output, and report generation
    """
    
    def __init__(self, log_dir: str = "logs", report_dir: str = "reports", console_output: bool = True):
        """
        Initialize the logger
        
        Args:
            log_dir: Directory for storing log files
            report_dir: Directory for storing generated reports
            console_output: Whether to print logs to console
        """
        self.log_dir = log_dir
        self.report_dir = report_dir
        self.console_output = console_output
        self.current_log_file: Optional[str] = None
        self.session_logs: List[LogEntry] = []
        self._create_directories()
        
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist"""
        for directory in [self.log_dir, self.report_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
                self._log_to_console(f"Created directory: {directory}", LogLevel.INFO)
    
    def _get_session_filename(self) -> str:
        """Generate a unique filename for the current session"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"session_{timestamp}.log"
    
    def _log_to_console(self, message: str, level: LogLevel) -> None:
        """Print log message to console with color coding"""
        if not self.console_output:
            return
        
        # Color codes for different log levels
        colors = {
            LogLevel.INFO: '\033[92m',      # Green
            LogLevel.WARNING: '\033[93m',   # Yellow
            LogLevel.ERROR: '\033[91m',     # Red
            LogLevel.DEBUG: '\033[96m',     # Cyan
            LogLevel.ATTACK: '\033[95m',    # Magenta
            LogLevel.SCAN: '\033[94m'       # Blue
        }
        reset = '\033[0m'
        
        color = colors.get(level, '\033[97m')
        print(f"{color}{message}{reset}")
    
    def _write_to_file(self, entry: LogEntry) -> None:
        """Write log entry to file"""
        if not self.current_log_file:
            self.start_new_session()
        
        filepath = os.path.join(self.log_dir, self.current_log_file)
        try:
            with open(filepath, 'a', encoding='utf-8') as f:
                f.write(entry.to_string() + '\n')
        except Exception as e:
            self._log_to_console(f"Failed to write to log file: {e}", LogLevel.ERROR)
    
    def start_new_session(self) -> str:
        """
        Start a new logging session
        
        Returns:
            Path to the new log file
        """
        self.current_log_file = self._get_session_filename()
        self.session_logs = []
        
        # Write session header
        header = f"""
{'='*80}
BLUETOOTH DEAUTHENTICATION TOOL - SESSION LOG
Session Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}
        """
        
        filepath = os.path.join(self.log_dir, self.current_log_file)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(header.strip() + '\n')
        
        self.info(f"Logging session started: {self.current_log_file}", "Logger")
        return filepath
    
    def _add_entry(self, level: LogLevel, module: str, message: str, details: Optional[Dict] = None) -> None:
        """
        Add a log entry
        
        Args:
            level: Log severity level
            module: Source module name
            message: Log message
            details: Additional structured data
        """
        entry = LogEntry(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            level=level.value,
            module=module,
            message=message,
            details=details
        )
        
        self.session_logs.append(entry)
        self._log_to_console(entry.to_string(), level)
        self._write_to_file(entry)
    
    # Public logging methods
    def info(self, message: str, module: str = "System", details: Optional[Dict] = None) -> None:
        """Log an info message"""
        self._add_entry(LogLevel.INFO, module, message, details)
    
    def warning(self, message: str, module: str = "System", details: Optional[Dict] = None) -> None:
        """Log a warning message"""
        self._add_entry(LogLevel.WARNING, module, message, details)
    
    def error(self, message: str, module: str = "System", details: Optional[Dict] = None) -> None:
        """Log an error message"""
        self._add_entry(LogLevel.ERROR, module, message, details)
    
    def debug(self, message: str, module: str = "System", details: Optional[Dict] = None) -> None:
        """Log a debug message"""
        self._add_entry(LogLevel.DEBUG, module, message, details)
    
    def attack(self, message: str, module: str = "Attacker", details: Optional[Dict] = None) -> None:
        """Log an attack-related event"""
        self._add_entry(LogLevel.ATTACK, module, message, details)
    
    def scan(self, message: str, module: str = "Scanner", details: Optional[Dict] = None) -> None:
        """Log a scan-related event"""
        self._add_entry(LogLevel.SCAN, module, message, details)
    
    # Specialized logging methods
    def log_scan_start(self, scan_type: str, interface: str) -> None:
        """Log the start of a device scan"""
        self.scan(
            f"Starting {scan_type} scan",
            "Scanner",
            {
                'scan_type': scan_type,
                'interface': interface,
                'timestamp': datetime.now().isoformat()
            }
        )
    
    def log_scan_complete(self, devices_found: int, classic_count: int, ble_count: int) -> None:
        """Log the completion of a device scan"""
        self.scan(
            f"Scan complete: {devices_found} devices found",
            "Scanner",
            {
                'total_devices': devices_found,
                'classic_devices': classic_count,
                'ble_devices': ble_count,
                'duration_seconds': 0  # Will be calculated by caller
            }
        )
    
    def log_device_discovered(self, device: Dict) -> None:
        """Log a discovered device"""
        self.scan(
            f"Device discovered: {device.get('name', 'Unknown')}",
            "Scanner",
            {
                'mac': device.get('mac'),
                'name': device.get('name'),
                'type': device.get('type'),
                'rssi': device.get('rssi')
            }
        )
    
    def log_attack_start(self, target: Dict, method: str, duration: int, parameters: Dict) -> None:
        """
        Log the start of an attack
        
        Args:
            target: Target device information
            method: Attack method (L2CAP Flood / Deauthentication)
            duration: Attack duration in seconds
            parameters: Attack parameters (packet_size, threads, etc.)
        """
        self.attack(
            f"ATTACK STARTED on {target.get('name', target.get('mac'))} using {method}",
            "Attacker",
            {
                'target_mac': target.get('mac'),
                'target_name': target.get('name'),
                'target_type': target.get('type'),
                'attack_method': method,
                'duration_seconds': duration,
                'parameters': parameters,
                'start_time': datetime.now().isoformat()
            }
        )
    
    def log_attack_progress(self, packets_sent: int, elapsed_seconds: float, active_threads: int = 0) -> None:
        """Log attack progress update"""
        self.debug(
            f"Attack progress: {packets_sent} packets sent",
            "Attacker",
            {
                'packets_sent': packets_sent,
                'elapsed_seconds': round(elapsed_seconds, 2),
                'active_threads': active_threads,
                'packets_per_second': round(packets_sent / elapsed_seconds, 2) if elapsed_seconds > 0 else 0
            }
        )
    
    def log_attack_complete(self, success: bool, total_packets: int, duration: float, details: str = "") -> None:
        """Log attack completion"""
        status = "SUCCESS" if success else "FAILED"
        self.attack(
            f"Attack {status}: {total_packets} packets in {duration:.2f}s",
            "Attacker",
            {
                'success': success,
                'total_packets': total_packets,
                'duration_seconds': round(duration, 2),
                'packets_per_second': round(total_packets / duration, 2) if duration > 0 else 0,
                'details': details
            }
        )
    
    def log_attack_stop(self, reason: str = "Manual stop") -> None:
        """Log attack stoppage"""
        self.attack(
            f"Attack stopped: {reason}",
            "Attacker",
            {
                'reason': reason,
                'timestamp': datetime.now().isoformat()
            }
        )
    
    def log_system_status(self, status: str, details: Optional[Dict] = None) -> None:
        """Log system status information"""
        self.info(
            f"System status: {status}",
            "System",
            details
        )
    
    def log_error_with_context(self, error: Exception, context: str, details: Optional[Dict] = None) -> None:
        """Log an error with full context"""
        error_details = {
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            **(details or {})
        }
        self.error(
            f"Error in {context}: {str(error)}",
            "System",
            error_details
        )
    
    # Report generation methods
    def generate_session_report(self) -> str:
        """
        Generate a comprehensive report for the current session
        
        Returns:
            Path to the generated report file
        """
        if not self.session_logs:
            self.warning("No logs to generate report", "Reporter")
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(self.report_dir, f"report_{timestamp}.txt")
        
        # Calculate statistics
        attack_entries = [log for log in self.session_logs if log.level == LogLevel.ATTACK.value]
        scan_entries = [log for log in self.session_logs if log.level == LogLevel.SCAN.value]
        error_entries = [log for log in self.session_logs if log.level == LogLevel.ERROR.value]
        
        # Find attack start and completion
        attack_start = None
        attack_complete = None
        for log in attack_entries:
            if "STARTED" in log.message:
                attack_start = log
            elif "SUCCESS" in log.message or "FAILED" in log.message:
                attack_complete = log
        
        with open(report_file, 'w', encoding='utf-8') as f:
            # Header
            f.write("="*80 + "\n")
            f.write("BLUETOOTH DEAUTHENTICATION TOOL - SESSION REPORT\n")
            f.write("="*80 + "\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Session Log: {self.current_log_file}\n\n")
            
            # Executive Summary
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-"*40 + "\n")
            f.write(f"Total Log Entries: {len(self.session_logs)}\n")
            f.write(f"Attack Events: {len(attack_entries)}\n")
            f.write(f"Scan Events: {len(scan_entries)}\n")
            f.write(f"Errors: {len(error_entries)}\n\n")
            
            # Attack Summary
            f.write("ATTACK SUMMARY\n")
            f.write("-"*40 + "\n")
            if attack_start:
                f.write(f"Attack Started: {attack_start.timestamp}\n")
                if attack_start.details:
                    f.write(f"Target: {attack_start.details.get('target_name', 'Unknown')}\n")
                    f.write(f"Target MAC: {attack_start.details.get('target_mac', 'Unknown')}\n")
                    f.write(f"Method: {attack_start.details.get('attack_method', 'Unknown')}\n")
                    f.write(f"Duration: {attack_start.details.get('duration_seconds', 0)} seconds\n")
            if attack_complete:
                f.write(f"Attack Completed: {attack_complete.timestamp}\n")
                if attack_complete.details:
                    f.write(f"Success: {attack_complete.details.get('success', False)}\n")
                    f.write(f"Total Packets: {attack_complete.details.get('total_packets', 0)}\n")
                    f.write(f"Packets/sec: {attack_complete.details.get('packets_per_second', 0)}\n")
            f.write("\n")
            
            # Full Log
            f.write("FULL LOG\n")
            f.write("-"*40 + "\n")
            for log in self.session_logs:
                f.write(log.to_string() + "\n")
            
            # Footer
            f.write("\n" + "="*80 + "\n")
            f.write("END OF REPORT - FOR EDUCATIONAL PURPOSES ONLY\n")
            f.write("="*80 + "\n")
        
        self.info(f"Session report generated: {report_file}", "Reporter")
        return report_file
    
    def export_to_csv(self, filename: Optional[str] = None) -> str:
        """
        Export logs to CSV format
        
        Args:
            filename: Output filename (auto-generated if not provided)
            
        Returns:
            Path to the generated CSV file
        """
        if not self.session_logs:
            self.warning("No logs to export", "Reporter")
            return ""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.report_dir, f"logs_{timestamp}.csv")
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Level', 'Module', 'Message', 'Details'])
            
            for log in self.session_logs:
                writer.writerow([
                    log.timestamp,
                    log.level,
                    log.module,
                    log.message,
                    json.dumps(log.details) if log.details else ''
                ])
        
        self.info(f"Logs exported to CSV: {filename}", "Reporter")
        return filename
    
    def export_to_json(self, filename: Optional[str] = None) -> str:
        """
        Export logs to JSON format
        
        Args:
            filename: Output filename (auto-generated if not provided)
            
        Returns:
            Path to the generated JSON file
        """
        if not self.session_logs:
            self.warning("No logs to export", "Reporter")
            return ""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.report_dir, f"logs_{timestamp}.json")
        
        export_data = {
            'session_info': {
                'session_file': self.current_log_file,
                'export_time': datetime.now().isoformat(),
                'total_entries': len(self.session_logs)
            },
            'logs': [log.to_dict() for log in self.session_logs]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)
        
        self.info(f"Logs exported to JSON: {filename}", "Reporter")
        return filename
    
    def get_logs_by_level(self, level: LogLevel) -> List[LogEntry]:
        """Get all logs of a specific level"""
        return [log for log in self.session_logs if log.level == level.value]
    
    def get_recent_logs(self, count: int = 50) -> List[LogEntry]:
        """Get the most recent N logs"""
        return self.session_logs[-count:] if self.session_logs else []
    
    def clear_session_logs(self) -> None:
        """Clear all logs from the current session (does not delete file)"""
        self.session_logs = []
        self.info("Session logs cleared", "Logger")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get logging statistics for the current session"""
        if not self.session_logs:
            return {'total_entries': 0}
        
        levels = {}
        for log in self.session_logs:
            levels[log.level] = levels.get(log.level, 0) + 1
        
        modules = {}
        for log in self.session_logs:
            modules[log.module] = modules.get(log.module, 0) + 1
        
        return {
            'total_entries': len(self.session_logs),
            'by_level': levels,
            'by_module': modules,
            'session_file': self.current_log_file,
            'first_log': self.session_logs[0].timestamp if self.session_logs else None,
            'last_log': self.session_logs[-1].timestamp if self.session_logs else None
        }


# Global logger instance for easy import
_default_logger = None

def get_logger() -> AttackLogger:
    """
    Get the global logger instance (singleton pattern)
    
    Returns:
        Global AttackLogger instance
    """
    global _default_logger
    if _default_logger is None:
        _default_logger = AttackLogger()
        _default_logger.start_new_session()
    return _default_logger


# Convenience functions for global logging
def log_info(message: str, module: str = "System", details: Optional[Dict] = None) -> None:
    """Convenience function for info logging"""
    get_logger().info(message, module, details)

def log_warning(message: str, module: str = "System", details: Optional[Dict] = None) -> None:
    """Convenience function for warning logging"""
    get_logger().warning(message, module, details)

def log_error(message: str, module: str = "System", details: Optional[Dict] = None) -> None:
    """Convenience function for error logging"""
    get_logger().error(message, module, details)

def log_attack(message: str, module: str = "Attacker", details: Optional[Dict] = None) -> None:
    """Convenience function for attack logging"""
    get_logger().attack(message, module, details)

def log_scan(message: str, module: str = "Scanner", details: Optional[Dict] = None) -> None:
    """Convenience function for scan logging"""
    get_logger().scan(message, module, details)


# Test the logger module
if __name__ == "__main__":
    print("Testing AttackLogger module...")
    
    # Create logger instance
    logger = AttackLogger(console_output=True)
    logger.start_new_session()
    
    # Test various log types
    logger.info("Application started", "Main")
    logger.warning("Low battery detected", "System", {"battery_level": 15})
    logger.scan("Starting Bluetooth scan", "Scanner", {"interface": "hci0"})
    logger.log_device_discovered({
        'mac': 'AA:BB:CC:DD:EE:FF',
        'name': 'Test Headphones',
        'type': 'BR/EDR',
        'rssi': -45
    })
    logger.log_attack_start(
        target={'mac': 'AA:BB:CC:DD:EE:FF', 'name': 'Test Device', 'type': 'BR/EDR'},
        method="L2CAP Flood",
        duration=30,
        parameters={'packet_size': 600, 'threads': 200}
    )
    logger.log_attack_progress(packets_sent=5000, elapsed_seconds=10, active_threads=200)
    logger.log_attack_complete(success=True, total_packets=15000, duration=30)
    logger.info("Application shutdown", "Main")
    
    # Generate report
    report_file = logger.generate_session_report()
    print(f"\nReport generated: {report_file}")
    
    # Show statistics
    stats = logger.get_statistics()
    print(f"\nStatistics: {json.dumps(stats, indent=2)}")
    
    print("\nLogger test complete!")