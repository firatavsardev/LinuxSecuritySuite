"""
Theme and Stylesheet for LinuxSecuritySuite
Authentic Burp Suite Professional aesthetic.
"""

# Authentic Burp Suite Professional Palette (Dark)
THEME = {
    "bg_main": "#212121",       # Real Burp background
    "bg_sec": "#2b2b2b",        # Secondary dark
    "bg_card": "#2b2b2b",       # Card background
    "bg_input": "#1a1a1a",      # Inset areas/inputs
    "bg_hover": "#333333",      
    
    "accent": "#ff6633",        # Signature Burp Orange
    "accent_dim": "#cc5229",
    "accent_light": "#ff8855",
    
    "text_main": "#e8e8e8",
    "text_sec": "#999999",
    "text_dim": "#666666",
    "text_inverse": "#ffffff",
    
    "success": "#3fb242",
    "warning": "#ff9800",
    "error": "#d32f2f",
    "info": "#2196f3",
    
    "border": "#3c3c3c",        # Burp's thin gray borders
    "border_light": "#4a4a4a",
    "border_focus": "#ff6633",
    
    "table_alt": "#252525",
    "table_selected": "#ff6633",
    
    "font_main": "Segoe UI",
    "font_mono": "Consolas",
    "font_size": "12px",        # Compact font
    "font_size_small": "10px",
    "font_size_large": "14px",
    "font_size_title": "16px"
}

def get_stylesheet(theme):
    """Generate QSS based on theme dictionary"""
    return f"""
    QMainWindow {{
        background-color: {theme["bg_main"]};
        color: {theme["text_main"]};
    }}
    
    QWidget {{
        font-family: '{theme["font_main"]}', 'Ubuntu', sans-serif;
        font-size: {theme["font_size"]};
        color: {theme["text_main"]};
    }}
    
    QFrame.card {{
        background-color: {theme["bg_card"]};
        border-radius: 2px;
        border: 1px solid {theme["border"]};
    }}
    
    QFrame.header {{
        background-color: {theme["bg_sec"]};
        border-bottom: 2px solid {theme["accent"]};
    }}
    
    QLabel {{
        color: {theme["text_main"]};
        background: transparent;
    }}
    
    QLabel.title {{
        font-size: {theme["font_size_title"]};
        font-weight: bold;
        color: {theme["text_main"]};
    }}
    
    QLabel.section {{
        font-weight: 600;
        color: {theme["accent"]};
        text-transform: uppercase;
    }}
    
    QPushButton.nav-btn {{
        background-color: {theme["bg_sec"]};
        color: {theme["text_sec"]};
        border: none;
        padding: 8px 20px;
        font-weight: 600;
        border-bottom: 3px solid transparent;
        text-transform: uppercase;
    }}
    
    QPushButton.nav-btn:hover {{
        background-color: {theme["bg_hover"]};
        color: {theme["text_main"]};
    }}
    
    QPushButton.nav-btn:checked {{
        color: {theme["accent"]};
        background-color: {theme["bg_main"]};
        border-bottom: 3px solid {theme["accent"]};
    }}
    
    QPushButton {{
        background-color: {theme["bg_card"]};
        color: {theme["text_main"]};
        border: 1px solid {theme["border"]};
        padding: 5px 12px;
        border-radius: 2px;
    }}
    
    QPushButton:hover {{
        background-color: {theme["bg_hover"]};
        border-color: {theme["border_light"]};
    }}
    
    QPushButton.primary {{
        background-color: {theme["accent"]};
        color: {theme["text_inverse"]};
        border: none;
        font-weight: 600;
    }}
    
    QPushButton.primary:hover {{
        background-color: {theme["accent_dim"]};
    }}
    
    QLineEdit, QTextEdit, QComboBox, QSpinBox {{
        background-color: {theme["bg_input"]};
        color: {theme["text_main"]};
        border: 1px solid {theme["border"]};
        border-radius: 2px;
        padding: 4px;
    }}
    
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
        border-color: {theme["accent"]};
    }}
    
    QTableWidget {{
        background-color: {theme["bg_main"]};
        alternate-background-color: {theme["table_alt"]};
        color: {theme["text_main"]};
        gridline-color: {theme["border"]};
        border: 1px solid {theme["border"]};
    }}
    
    QHeaderView::section {{
        background-color: {theme["bg_sec"]};
        color: {theme["text_main"]};
        padding: 4px;
        border: 1px solid {theme["border"]};
        font-weight: bold;
    }}
    
    QTabWidget::pane {{
        border: 1px solid {theme["border"]};
        background-color: {theme["bg_main"]};
        top: -1px;
    }}
    
    QTabBar::tab {{
        background-color: {theme["bg_sec"]};
        color: {theme["text_sec"]};
        padding: 6px 15px;
        border: 1px solid {theme["border"]};
        border-bottom: none;
        margin-right: 1px;
        text-transform: uppercase;
        font-weight: 600;
        font-size: {theme["font_size_small"]};
    }}
    
    QTabBar::tab:selected {{
        background-color: {theme["bg_main"]};
        color: {theme["accent"]};
        border-bottom: 2px solid {theme["bg_main"]};
    }}
    
    QTabBar::tab:hover:!selected {{
        background-color: {theme["bg_hover"]};
    }}
    
    QProgressBar {{
        background-color: {theme["bg_sec"]};
        border: 1px solid {theme["border"]};
        border-radius: 2px;
        text-align: center;
    }}
    
    QProgressBar::chunk {{
        background-color: {theme["accent"]};
    }}
    
    QGroupBox {{
        background-color: {theme["bg_main"]};
        border: 1px solid {theme["border"]};
        border-radius: 2px;
        margin-top: 12px;
        padding-top: 10px;
    }}
    
    QGroupBox::title {{
        color: {theme["accent"]};
        subcontrol-origin: margin;
        padding: 0 5px;
        font-weight: 600;
        text-transform: uppercase;
    }}
    
    QRadioButton {{
        spacing: 8px;
        color: {theme["text_main"]};
    }}
    
    QRadioButton::indicator {{
        width: 14px;
        height: 14px;
        border-radius: 7px;
        border: 1px solid {theme["border"]};
        background-color: {theme["bg_input"]};
    }}
    
    QRadioButton::indicator:checked {{
        background-color: {theme["accent"]};
        border: 2px solid {theme["bg_main"]};
    }}
    
    QRadioButton::indicator:hover {{
        border-color: {theme["accent_light"]};
    }}
    
    QRadioButton:disabled {{
        color: {theme["text_dim"]};
    }}

    QStatusBar {{
        background-color: {theme["bg_sec"]};
        color: {theme["text_sec"]};
        border-top: 1px solid {theme["border"]};
    }}
    """

# Default export
STYLESHEET = get_stylesheet(THEME)
