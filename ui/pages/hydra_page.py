"""
Hydra Page
GUI interface for THC Hydra password testing.

⚠️ WARNING: This tool is for AUTHORIZED SECURITY TESTING ONLY.
Unauthorized use is ILLEGAL.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QTextEdit,
    QGroupBox, QComboBox, QSpinBox, QMessageBox, QCheckBox,
    QFileDialog, QSplitter
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ui.theme import THEME
from core.hydra_wrapper import HydraWrapper, HydraConfig, HydraService, HydraResult


class HydraWorker(QThread):
    """Background worker for Hydra"""
    output = Signal(str)
    result = Signal(object)
    finished = Signal(list)
    error = Signal(str)
    
    def __init__(self, wrapper: HydraWrapper, config: HydraConfig):
        super().__init__()
        self.wrapper = wrapper
        self.config = config
    
    def run(self):
        try:
            results = self.wrapper.run(
                self.config,
                output_callback=lambda line: self.output.emit(line),
                result_callback=lambda r: self.result.emit(r)
            )
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class HydraPage(QWidget):
    """Hydra integration page - Simplified and Clear Design"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.wrapper = HydraWrapper()
        self.worker = None
        self._setup_ui()
        self._check_hydra()
    
    def _setup_ui(self):
        """Setup page UI with cleaner layout"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # ============ WARNING BANNER ============
        warning = QFrame()
        warning.setStyleSheet(f"""
            background-color: {THEME['warning']};
            border-radius: 4px;
        """)
        warning.setFixedHeight(40)
        warning_layout = QHBoxLayout(warning)
        warning_layout.setContentsMargins(15, 0, 15, 0)
        
        warning_label = QLabel(
            "⚠️ LEGAL DISCLAIMER: For AUTHORIZED SECURITY TESTING ONLY. Unauthorized use is ILLEGAL."
        )
        warning_label.setStyleSheet(f"color: {THEME['text_inverse']}; font-weight: 600; font-size: 12px;")
        warning_layout.addWidget(warning_label)
        
        layout.addWidget(warning)
        
        # ============ HYDRA STATUS ============
        self.lbl_hydra_status = QLabel("Checking Hydra...")
        self.lbl_hydra_status.setStyleSheet(f"""
            color: {THEME['text_sec']};
            padding: 8px 15px;
            background-color: {THEME['bg_card']};
            border-radius: 4px;
        """)
        layout.addWidget(self.lbl_hydra_status)
        
        # ============ MAIN CONTENT - Two Columns ============
        main_splitter = QSplitter(Qt.Horizontal)
        
        # LEFT SIDE - Configuration
        left_panel = QFrame()
        left_panel.setStyleSheet(f"background-color: {THEME['bg_card']}; border-radius: 4px;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(15, 15, 15, 15)
        left_layout.setSpacing(12)
        
        # Title
        title = QLabel("🎯 ATTACK SETTINGS")
        title.setStyleSheet(f"color: {THEME['accent']}; font-size: 14px; font-weight: bold;")
        left_layout.addWidget(title)
        
        # Target Section
        target_frame = QFrame()
        target_layout = QGridLayout(target_frame)
        target_layout.setContentsMargins(0, 0, 0, 0)
        target_layout.setSpacing(8)
        target_layout.setColumnStretch(1, 1)
        
        # Row 0: Target
        target_layout.addWidget(self._create_label("Target IP/Host:"), 0, 0)
        self.input_target = QLineEdit()
        self.input_target.setPlaceholderText("192.168.1.1 or hostname")
        target_layout.addWidget(self.input_target, 0, 1, 1, 2)
        
        # Row 1: Service + Port
        target_layout.addWidget(self._create_label("Service:"), 1, 0)
        self.combo_service = QComboBox()
        for service in HydraService:
            self.combo_service.addItem(service.value.upper(), service)
        self.combo_service.setMinimumWidth(120)
        target_layout.addWidget(self.combo_service, 1, 1)
        
        port_box = QHBoxLayout()
        port_box.addWidget(self._create_label("Port:"))
        self.spin_port = QSpinBox()
        self.spin_port.setRange(0, 65535)
        self.spin_port.setValue(0)
        self.spin_port.setSpecialValueText("Auto")
        self.spin_port.setFixedWidth(80)
        port_box.addWidget(self.spin_port)
        port_box.addStretch()
        target_layout.addLayout(port_box, 1, 2)
        
        left_layout.addWidget(target_frame)
        
        # Separator
        left_layout.addWidget(self._create_separator())
        
        # Username Section
        user_title = QLabel("👤 USERNAME")
        user_title.setStyleSheet(f"color: {THEME['text_sec']}; font-size: 11px; font-weight: bold;")
        left_layout.addWidget(user_title)
        
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Single username (e.g., admin)")
        left_layout.addWidget(self.input_username)
        
        user_file_layout = QHBoxLayout()
        self.input_userfile = QLineEdit()
        self.input_userfile.setPlaceholderText("Or select username wordlist file...")
        user_file_layout.addWidget(self.input_userfile)
        btn_browse_user = QPushButton("📁")
        btn_browse_user.setFixedWidth(35)
        btn_browse_user.clicked.connect(lambda: self._browse_file(self.input_userfile))
        user_file_layout.addWidget(btn_browse_user)
        left_layout.addLayout(user_file_layout)
        
        # Separator
        left_layout.addWidget(self._create_separator())
        
        # Password Section
        pass_title = QLabel("🔑 PASSWORD WORDLIST")
        pass_title.setStyleSheet(f"color: {THEME['text_sec']}; font-size: 11px; font-weight: bold;")
        left_layout.addWidget(pass_title)
        
        pass_file_layout = QHBoxLayout()
        self.input_passfile = QLineEdit()
        self.input_passfile.setPlaceholderText("Select password wordlist file...")
        pass_file_layout.addWidget(self.input_passfile)
        btn_browse_pass = QPushButton("📁")
        btn_browse_pass.setFixedWidth(35)
        btn_browse_pass.clicked.connect(lambda: self._browse_file(self.input_passfile))
        pass_file_layout.addWidget(btn_browse_pass)
        left_layout.addLayout(pass_file_layout)
        
        # Separator
        left_layout.addWidget(self._create_separator())
        
        # Options
        opt_title = QLabel("⚙️ OPTIONS")
        opt_title.setStyleSheet(f"color: {THEME['text_sec']}; font-size: 11px; font-weight: bold;")
        left_layout.addWidget(opt_title)
        
        opt_layout = QHBoxLayout()
        opt_layout.addWidget(self._create_label("Threads:"))
        self.spin_threads = QSpinBox()
        self.spin_threads.setRange(1, 64)
        self.spin_threads.setValue(16)
        self.spin_threads.setFixedWidth(60)
        opt_layout.addWidget(self.spin_threads)
        opt_layout.addSpacing(20)
        
        self.chk_ssl = QCheckBox("SSL")
        opt_layout.addWidget(self.chk_ssl)
        
        self.chk_exit_first = QCheckBox("Stop on first")
        self.chk_exit_first.setChecked(True)
        opt_layout.addWidget(self.chk_exit_first)
        opt_layout.addStretch()
        left_layout.addLayout(opt_layout)
        
        left_layout.addStretch()
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_attack = QPushButton("⚔️ START ATTACK")
        self.btn_attack.setProperty("class", "primary")
        self.btn_attack.setMinimumHeight(40)
        self.btn_attack.clicked.connect(self._start_attack)
        
        self.btn_stop = QPushButton("⏹ STOP")
        self.btn_stop.setMinimumHeight(40)
        self.btn_stop.clicked.connect(self.stop_scan)
        self.btn_stop.setEnabled(False)
        
        btn_layout.addWidget(self.btn_attack)
        btn_layout.addWidget(self.btn_stop)
        left_layout.addLayout(btn_layout)
        
        main_splitter.addWidget(left_panel)
        
        # RIGHT SIDE - Output & Results
        right_panel = QFrame()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)
        
        # Output Log
        output_group = QGroupBox("📜 LIVE OUTPUT")
        output_layout = QVBoxLayout(output_group)
        output_layout.setContentsMargins(10, 15, 10, 10)
        
        self.txt_output = QTextEdit()
        self.txt_output.setReadOnly(True)
        self.txt_output.setStyleSheet(f"""
            font-family: '{THEME["font_mono"]}';
            font-size: 11px;
            background-color: {THEME["bg_input"]};
        """)
        self.txt_output.setPlaceholderText("Hydra output will appear here...")
        output_layout.addWidget(self.txt_output)
        
        right_layout.addWidget(output_group, 2)
        
        # Found Credentials
        creds_group = QGroupBox("🏆 FOUND CREDENTIALS")
        creds_layout = QVBoxLayout(creds_group)
        creds_layout.setContentsMargins(10, 15, 10, 10)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["TARGET", "SERVICE", "USERNAME", "PASSWORD"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        creds_layout.addWidget(self.table)
        
        right_layout.addWidget(creds_group, 1)
        
        main_splitter.addWidget(right_panel)
        
        # Set splitter sizes (40% left, 60% right)
        main_splitter.setSizes([400, 600])
        
        layout.addWidget(main_splitter, 1)
    
    def _create_label(self, text: str) -> QLabel:
        """Create styled label"""
        label = QLabel(text)
        label.setStyleSheet(f"color: {THEME['text_sec']};")
        return label
    
    def _create_separator(self) -> QFrame:
        """Create horizontal separator line"""
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"background-color: {THEME['border']};")
        line.setFixedHeight(1)
        return line
    
    def _check_hydra(self):
        """Check if Hydra is installed"""
        if self.wrapper.is_available():
            self.lbl_hydra_status.setText(f"✅ Hydra found: {self.wrapper.hydra_path}")
            self.lbl_hydra_status.setStyleSheet(f"""
                color: {THEME['success']};
                padding: 8px 15px;
                background-color: {THEME['bg_card']};
                border-radius: 4px;
            """)
        else:
            self.lbl_hydra_status.setText("❌ Hydra not found. Install: sudo apt install hydra")
            self.lbl_hydra_status.setStyleSheet(f"""
                color: {THEME['error']};
                padding: 8px 15px;
                background-color: {THEME['bg_card']};
                border-radius: 4px;
            """)
            self.btn_attack.setEnabled(False)
    
    def _browse_file(self, line_edit: QLineEdit):
        """Browse for file"""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select File", "", "All Files (*)"
        )
        if filepath:
            line_edit.setText(filepath)
    
    def _build_config(self) -> HydraConfig:
        """Build HydraConfig from form"""
        service = self.combo_service.currentData()
        port = self.spin_port.value() if self.spin_port.value() > 0 else None
        
        return HydraConfig(
            target=self.input_target.text().strip(),
            service=service,
            port=port,
            username=self.input_username.text().strip() or None,
            username_file=self.input_userfile.text().strip() or None,
            password_file=self.input_passfile.text().strip(),
            threads=self.spin_threads.value(),
            ssl=self.chk_ssl.isChecked(),
            exit_on_first=self.chk_exit_first.isChecked()
        )
    
    def _start_attack(self):
        """Start Hydra attack"""
        # Validate inputs
        if not self.input_target.text().strip():
            QMessageBox.warning(self, "Missing Input", "Please enter a target IP/hostname")
            return
        
        if not self.input_username.text().strip() and not self.input_userfile.text().strip():
            QMessageBox.warning(self, "Missing Input", "Please enter a username or select a username file")
            return
        
        if not self.input_passfile.text().strip():
            QMessageBox.warning(self, "Missing Input", "Please select a password wordlist file")
            return
        
        # Confirm
        reply = QMessageBox.warning(
            self,
            "⚠️ Confirm Attack",
            "Are you sure you want to start this attack?\n\n"
            "Only proceed if you have WRITTEN AUTHORIZATION.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            config = self._build_config()
            errors = self.wrapper.validate_config(config)
            
            if errors:
                QMessageBox.critical(self, "Validation Error", "\n".join(errors))
                return
            
            # Clear
            self.txt_output.clear()
            self.table.setRowCount(0)
            
            # Start worker
            self.worker = HydraWorker(self.wrapper, config)
            self.worker.output.connect(self._on_output)
            self.worker.result.connect(self._on_result)
            self.worker.finished.connect(self._on_finished)
            self.worker.error.connect(self._on_error)
            self.worker.start()
            
            self.btn_attack.setEnabled(False)
            self.btn_stop.setEnabled(True)
            self._on_output(f"Starting attack on {config.target}...")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def stop_scan(self):
        """Stop Hydra"""
        self.wrapper.stop()
        if self.worker:
            self.worker.wait(2000)
        
        self.btn_attack.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self._on_output("Attack stopped by user")
    
    def _on_output(self, line: str):
        """Handle output line"""
        self.txt_output.append(line)
    
    def _on_result(self, result: HydraResult):
        """Handle found credential"""
        row = self.table.rowCount()
        self.table.insertRow(row)
        
        self.table.setItem(row, 0, QTableWidgetItem(result.target))
        self.table.setItem(row, 1, QTableWidgetItem(result.service))
        self.table.setItem(row, 2, QTableWidgetItem(result.username))
        self.table.setItem(row, 3, QTableWidgetItem(result.password))
    
    def _on_finished(self, results: list):
        """Handle attack completion"""
        self._on_output(f"\n✅ Attack complete. Found {len(results)} credentials.")
        
        self.btn_attack.setEnabled(True)
        self.btn_stop.setEnabled(False)
    
    def _on_error(self, error: str):
        """Handle error"""
        self._on_output(f"❌ ERROR: {error}")
        QMessageBox.critical(self, "Error", error)
        
        self.btn_attack.setEnabled(True)
        self.btn_stop.setEnabled(False)
