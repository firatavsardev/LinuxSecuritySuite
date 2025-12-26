"""
Settings Page for LinuxSecuritySuite
Allows user to configure application preferences.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QGroupBox, QFrame, QPushButton,
    QMessageBox
)
from PySide6.QtCore import Signal
import yaml
import os

from ui.theme import THEME

class SettingsPage(QWidget):
    """Application settings and configuration page"""
    themeChanged = Signal(str)  # Signal to main window to update theme

    def __init__(self, parent=None):
        super().__init__(parent)
        self.config_path = "config.yaml"
        self._setup_ui()
        self._load_current_settings()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(20)

        # Title
        title = QLabel("⚙️ APPLICATION SETTINGS")
        title.setProperty("class", "title")
        layout.addWidget(title)

        # Appearance Section
        appearance_group = QGroupBox("VISUAL APPEARANCE")
        appearance_layout = QVBoxLayout(appearance_group)
        appearance_layout.setSpacing(15)

        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel("Application Theme:"))
        self.combo_theme = QComboBox()
        self.combo_theme.addItem("Dark Mode", "dark")
        self.combo_theme.addItem("Light Mode", "light")
        self.combo_theme.setFixedWidth(200)
        theme_layout.addWidget(self.combo_theme)
        theme_layout.addStretch()
        appearance_layout.addLayout(theme_layout)

        layout.addWidget(appearance_group)

        # Info Section
        info_group = QGroupBox("APPLICATION INFO")
        info_layout = QVBoxLayout(info_group)
        
        info_layout.addWidget(QLabel("Version: 1.0.0"))
        info_layout.addWidget(QLabel("Status: Stable"))
        info_layout.addWidget(QLabel("Author: SysMate Team"))
        
        layout.addWidget(info_group)

        layout.addStretch()

        # Save Button
        self.btn_save = QPushButton("💾 SAVE SETTINGS")
        self.btn_save.setProperty("class", "primary")
        self.btn_save.setMinimumHeight(45)
        self.btn_save.clicked.connect(self._save_settings)
        layout.addWidget(self.btn_save)

    def _load_current_settings(self):
        """Load settings from config.yaml"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    config = yaml.safe_load(f)
                    theme = config.get('app', {}).get('theme', 'dark')
                    index = self.combo_theme.findData(theme)
                    if index >= 0:
                        self.combo_theme.setCurrentIndex(index)
            except Exception:
                pass

    def _save_settings(self):
        """Save settings to config.yaml and update app"""
        selected_theme = self.combo_theme.currentData()
        
        # Update config file
        config = {}
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    config = yaml.safe_load(f) or {}
            except Exception:
                pass
        
        if 'app' not in config:
            config['app'] = {}
        
        config['app']['theme'] = selected_theme

        try:
            with open(self.config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
            
            # Emit signal to parent
            self.themeChanged.emit(selected_theme)
            
            QMessageBox.information(self, "Success", "Settings saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings: {e}")
