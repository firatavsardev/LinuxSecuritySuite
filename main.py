#!/usr/bin/env python3
"""
Linux Security Suite - Main Entry Point

A comprehensive security and system analysis application for Linux.
This tool is for AUTHORIZED SECURITY TESTING ONLY.

Usage:
    python main.py

Requirements:
    - Python 3.10+
    - PySide6
    - psutil
    - cryptography (optional, for RSA/AES)
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ui.main_window import MainWindow


def main():
    """Main application entry point"""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Linux Security Suite")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("LinuxSecuritySuite")
    
    # Set default font
    font = QFont("Segoe UI", 10)
    if not font.exactMatch():
        font = QFont("Ubuntu", 10)
    app.setFont(font)
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
