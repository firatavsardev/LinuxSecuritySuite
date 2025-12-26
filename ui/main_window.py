"""
Main Window for LinuxSecuritySuite
Burp Suite style tabbed interface.
"""
import sys
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QStackedWidget, QLabel, QFrame,
    QStatusBar
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QIcon, QFont

from ui.theme import STYLESHEET, THEME
from ui.pages.system_info_page import SystemInfoPage
from ui.pages.network_scan_page import NetworkScanPage
from ui.pages.port_scan_page import PortScanPage
from ui.pages.hydra_page import HydraPage
from ui.pages.crypto_page import CryptoPage
from ui.pages.settings_page import SettingsPage
import yaml
import os


class MainWindow(QMainWindow):
    """Main Application Window"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Linux Security Suite")
        self.setMinimumSize(1100, 750)
        
        # Set central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Apply theme
        self.setStyleSheet(STYLESHEET)
        
        self._setup_ui()
        self._setup_status_bar()
        self._setup_timer()
        self._load_saved_theme()
    
    def _load_saved_theme(self):
        """Load and apply theme from config"""
        if os.path.exists("config.yaml"):
            try:
                with open("config.yaml", 'r') as f:
                    config = yaml.safe_load(f)
                    theme = config.get('app', {}).get('theme', 'dark')
                    self.apply_theme(theme)
            except Exception:
                pass
    
    def _setup_ui(self):
        """Setup main UI layout"""
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # --- Navigation Bar (Tabs) ---
        self.nav_bar = QFrame()
        self.nav_bar.setStyleSheet(f"background-color: {THEME['bg_sec']}; border-bottom: 1px solid {THEME['border']};")
        self.nav_bar.setFixedHeight(35) # Much thinner like Burp
        nav_layout = QHBoxLayout(self.nav_bar)
        nav_layout.setContentsMargins(5, 0, 5, 0)
        nav_layout.setSpacing(1) # Tight spacing
        
        self.nav_buttons = []
        tabs = [
            ("System", 0),
            ("Network Scan", 1),
            ("Port Scan", 2),
            ("Hydra", 3),
            ("Crypto Tools", 4),
            ("Settings", 5),
        ]
        
        for text, idx in tabs:
            btn = QPushButton(text)
            btn.setProperty("class", "nav-btn")
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda checked, i=idx: self._switch_page(i))
            nav_layout.addWidget(btn)
            self.nav_buttons.append(btn)
            
        nav_layout.addStretch()
        
        # Add a mini title in the top right to save space
        mini_title = QLabel("LINUX SECURITY SUITE v1.0")
        mini_title.setStyleSheet(f"color: {THEME['accent']}; font-weight: bold; font-size: 10px; padding-right: 10px;")
        nav_layout.addWidget(mini_title)
        
        self.main_layout.addWidget(self.nav_bar)
        
        # --- Content Area ---
        self.stack = QStackedWidget()
        
        # Pages
        self.page_system = SystemInfoPage()
        self.page_network = NetworkScanPage()
        self.page_port = PortScanPage()
        self.page_hydra = HydraPage()
        self.page_crypto = CryptoPage()
        self.page_settings = SettingsPage()
        self.page_settings.themeChanged.connect(self.apply_theme)
        
        self.stack.addWidget(self.page_system)
        self.stack.addWidget(self.page_network)
        self.stack.addWidget(self.page_port)
        self.stack.addWidget(self.page_hydra)
        self.stack.addWidget(self.page_crypto)
        self.stack.addWidget(self.page_settings)
        
        self.main_layout.addWidget(self.stack)
        
    def _setup_status_bar(self):
        """Setup application status bar"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def _setup_timer(self):
        """Setup timer for periodic updates"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_timer)
        self.timer.start(2000) # Update every 2 seconds
        
    def _switch_page(self, index):
        """Switch stacked widget page"""
        self.stack.setCurrentIndex(index)
        
        # Update button states
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

    def apply_theme(self, theme_name: str):
        """Apply selected theme to the application"""
        # Since we are moving to an authentic look, we use the main THEME from theme.py
        from ui.theme import STYLESHEET
        self.setStyleSheet(STYLESHEET)
        self.set_status(f"Theme updated to {theme_name.capitalize()}")
    
    def _on_timer(self):
        """Timer callback for updates"""
        # Periodic tasks can be added here
        pass
        
    def set_status(self, message):
        """Update status bar message"""
        self.status_bar.showMessage(message)
