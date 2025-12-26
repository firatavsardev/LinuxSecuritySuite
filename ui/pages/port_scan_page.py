"""
Port Scan Page
TCP port scanning with service detection and Nmap integration.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QProgressBar, QTextEdit,
    QGroupBox, QComboBox, QSpinBox, QMessageBox, QCheckBox,
    QRadioButton, QButtonGroup
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ui.theme import THEME
from core.port_scanner import PortScanner, NmapScanner, ScanProfile, NmapScanType


class PortScanWorker(QThread):
    """Background worker for TCP Connect port scanning"""
    progress = Signal(int, int, int)
    finished = Signal(list)
    error = Signal(str)
    log = Signal(str)
    
    def __init__(self, scanner: PortScanner, host: str, ports: list, profile: ScanProfile):
        super().__init__()
        self.scanner = scanner
        self.host = host
        self.ports = ports
        self.profile = profile
    
    def run(self):
        try:
            self.log.emit(f"[TCP Connect] Starting scan on {self.host}...")
            results = self.scanner.scan_host(
                self.host,
                ports=self.ports,
                profile=self.profile,
                progress_callback=self._on_progress
            )
            self.log.emit(f"Scan complete. Found {len(results)} open ports.")
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))
    
    def _on_progress(self, completed: int, total: int, current_port: int):
        self.progress.emit(completed, total, current_port)


class NmapScanWorker(QThread):
    """Background worker for Nmap scanning"""
    finished = Signal(list)
    error = Signal(str)
    log = Signal(str)
    
    def __init__(self, scanner: NmapScanner, host: str, ports: str, 
                 scan_type: NmapScanType, version_detect: bool):
        super().__init__()
        self.scanner = scanner
        self.host = host
        self.ports = ports
        self.scan_type = scan_type
        self.version_detect = version_detect
    
    def run(self):
        try:
            self.log.emit(f"[NMAP] Starting {self.scan_type.name} scan on {self.host}...")
            results = self.scanner.scan(
                self.host,
                ports=self.ports,
                scan_type=self.scan_type,
                version_detection=self.version_detect,
                output_callback=lambda line: self.log.emit(line)
            )
            self.log.emit(f"Nmap scan complete. Found {len(results)} open ports.")
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class PortScanPage(QWidget):
    """Port scanning page with TCP Connect and Nmap support"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scanner = PortScanner()
        self.nmap_scanner = NmapScanner()
        self.worker = None
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # ============ SCANNER TYPE SELECTION ============
        type_frame = QFrame()
        type_frame.setStyleSheet(f"background-color: {THEME['bg_card']}; border-radius: 4px; padding: 10px;")
        type_layout = QHBoxLayout(type_frame)
        type_layout.setContentsMargins(15, 8, 15, 8)
        
        type_layout.addWidget(QLabel("Scanner:"))
        
        self.btn_group = QButtonGroup(self)
        
        self.radio_tcp = QRadioButton("🔌 TCP Connect (Native)")
        self.radio_tcp.setToolTip("Fast, no external dependencies")
        self.btn_group.addButton(self.radio_tcp, 0)
        type_layout.addWidget(self.radio_tcp)
        
        self.radio_nmap = QRadioButton("🗺️ Nmap (Advanced)")
        self.radio_nmap.setToolTip("More features, requires Nmap installation")
        self.btn_group.addButton(self.radio_nmap, 1)
        type_layout.addWidget(self.radio_nmap)
        
        # Nmap status and default selection
        if self.nmap_scanner.is_available():
            self.lbl_nmap_status = QLabel("✅ Nmap available")
            self.lbl_nmap_status.setStyleSheet(f"color: {THEME['success']}; font-size: 10px;")
            self.radio_nmap.setChecked(True) # Default to Nmap if available
        else:
            self.lbl_nmap_status = QLabel("⚠️ Nmap not found (Install to use)")
            self.lbl_nmap_status.setStyleSheet(f"color: {THEME['warning']}; font-size: 10px;")
            # Keep radio_nmap enabled as per user request to allow switching/viewing options
            self.radio_tcp.setChecked(True) # But still fallback to TCP as default
        
        type_layout.addWidget(self.lbl_nmap_status)
        type_layout.addStretch()
        
        # Toggle handler
        self.radio_tcp.toggled.connect(self._on_scanner_changed)
        
        layout.addWidget(type_frame)
        
        # ============ CONFIGURATION ============
        controls = QGroupBox("SCAN CONFIGURATION")
        controls_layout = QGridLayout(controls)
        controls_layout.setSpacing(10)
        
        # Target host
        controls_layout.addWidget(QLabel("Target Host:"), 0, 0)
        self.input_host = QLineEdit()
        self.input_host.setPlaceholderText("IP address or hostname (e.g., 192.168.1.1)")
        controls_layout.addWidget(self.input_host, 0, 1, 1, 2)
        
        # --- TCP Options ---
        self.tcp_options = QFrame()
        tcp_layout = QGridLayout(self.tcp_options)
        tcp_layout.setContentsMargins(0, 0, 0, 0)
        tcp_layout.setSpacing(10)
        
        tcp_layout.addWidget(QLabel("Profile:"), 0, 0)
        self.combo_profile = QComboBox()
        self.combo_profile.addItems(["Quick (Top 20)", "Common (Top 100)", "Full (1-65535)", "Custom"])
        self.combo_profile.currentIndexChanged.connect(self._on_profile_changed)
        tcp_layout.addWidget(self.combo_profile, 0, 1)
        
        tcp_layout.addWidget(QLabel("Custom Ports:"), 0, 2)
        self.input_ports = QLineEdit()
        self.input_ports.setPlaceholderText("22,80,443 or 1-1024")
        self.input_ports.setEnabled(False)
        tcp_layout.addWidget(self.input_ports, 0, 3)
        
        tcp_layout.addWidget(QLabel("Timeout:"), 1, 0)
        self.spin_timeout = QSpinBox()
        self.spin_timeout.setRange(1, 10)
        self.spin_timeout.setValue(1)
        self.spin_timeout.setSuffix(" s")
        tcp_layout.addWidget(self.spin_timeout, 1, 1)
        
        tcp_layout.addWidget(QLabel("Threads:"), 1, 2)
        self.spin_threads = QSpinBox()
        self.spin_threads.setRange(10, 500)
        self.spin_threads.setValue(100)
        tcp_layout.addWidget(self.spin_threads, 1, 3)
        
        self.chk_banner = QCheckBox("Grab Banners")
        tcp_layout.addWidget(self.chk_banner, 2, 0, 1, 2)
        
        controls_layout.addWidget(self.tcp_options, 1, 0, 1, 3)
        
        # --- Nmap Options ---
        self.nmap_options = QFrame()
        self.nmap_options.hide()
        nmap_layout = QGridLayout(self.nmap_options)
        nmap_layout.setContentsMargins(0, 0, 0, 0)
        nmap_layout.setSpacing(10)
        
        nmap_layout.addWidget(QLabel("Scan Type:"), 0, 0)
        self.combo_nmap_type = QComboBox()
        self.combo_nmap_type.addItem("TCP Connect (-sT)", NmapScanType.CONNECT)
        self.combo_nmap_type.addItem("SYN Stealth (-sS) ⚠️ Root", NmapScanType.SYN)
        self.combo_nmap_type.addItem("Version Detection (-sV)", NmapScanType.VERSION)
        self.combo_nmap_type.addItem("Aggressive (-A) ⚠️ Root", NmapScanType.AGGRESSIVE)
        nmap_layout.addWidget(self.combo_nmap_type, 0, 1)
        
        nmap_layout.addWidget(QLabel("Ports:"), 0, 2)
        self.input_nmap_ports = QLineEdit()
        self.input_nmap_ports.setPlaceholderText("22,80,443 or 1-1000 (empty = top 1000)")
        nmap_layout.addWidget(self.input_nmap_ports, 0, 3)
        
        self.chk_version = QCheckBox("Version Detection (-sV)")
        nmap_layout.addWidget(self.chk_version, 1, 0, 1, 2)
        
        controls_layout.addWidget(self.nmap_options, 2, 0, 1, 3)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_scan = QPushButton("🔍 START SCAN")
        self.btn_scan.setProperty("class", "primary")
        self.btn_scan.clicked.connect(self._start_scan)
        
        self.btn_stop = QPushButton("⏹ STOP")
        self.btn_stop.clicked.connect(self.stop_scan)
        self.btn_stop.setEnabled(False)
        
        self.btn_clear = QPushButton("🗑 CLEAR")
        self.btn_clear.clicked.connect(self._clear_results)
        
        btn_layout.addWidget(self.btn_scan)
        btn_layout.addWidget(self.btn_stop)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addStretch()
        
        controls_layout.addLayout(btn_layout, 3, 0, 1, 3)
        
        layout.addWidget(controls)
        
        # Progress
        progress_frame = QFrame()
        progress_layout = QHBoxLayout(progress_frame)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%v / %m (%p%)")
        progress_layout.addWidget(self.progress_bar, 1)
        
        self.lbl_status = QLabel("Ready")
        self.lbl_status.setStyleSheet(f"color: {THEME['text_sec']};")
        progress_layout.addWidget(self.lbl_status)
        
        layout.addWidget(progress_frame)
        
        # Results table
        results_group = QGroupBox("OPEN PORTS")
        results_layout = QVBoxLayout(results_group)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Port", "Service", "State", "Version", "Banner"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        results_layout.addWidget(self.table)
        
        stats_layout = QHBoxLayout()
        self.lbl_scanned = QLabel("Scanned: 0")
        self.lbl_open = QLabel("Open: 0")
        stats_layout.addWidget(self.lbl_scanned)
        stats_layout.addWidget(self.lbl_open)
        stats_layout.addStretch()
        results_layout.addLayout(stats_layout)
        
        layout.addWidget(results_group, 1)
        
        # Log
        log_group = QGroupBox("SCAN LOG")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setStyleSheet(f"""
            font-family: '{THEME["font_mono"]}';
            font-size: 11px;
        """)
        log_layout.addWidget(self.log_text)
        
        layout.addWidget(log_group)
    
    def _on_scanner_changed(self, checked: bool):
        """Toggle between TCP and Nmap options"""
        if checked:  # TCP mode
            self.tcp_options.show()
            self.nmap_options.hide()
        else:  # Nmap mode
            self.tcp_options.hide()
            self.nmap_options.show()
    
    def _on_profile_changed(self, index: int):
        self.input_ports.setEnabled(index == 3)
    
    def _start_scan(self):
        host = self.input_host.text().strip()
        if not host:
            QMessageBox.warning(self, "Error", "Please enter a target host")
            return
        
        self.table.setRowCount(0)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        
        if self.radio_tcp.isChecked():
            self._start_tcp_scan(host)
        else:
            self._start_nmap_scan(host)
        
        self.btn_scan.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.lbl_status.setText("Scanning...")
    
    def _start_tcp_scan(self, host: str):
        """Start TCP Connect scan"""
        self.scanner.timeout = self.spin_timeout.value()
        self.scanner.max_threads = self.spin_threads.value()
        self.scanner.grab_banner = self.chk_banner.isChecked()
        
        ports = None
        profile_idx = self.combo_profile.currentIndex()
        
        if profile_idx == 0:
            profile = ScanProfile.QUICK
        elif profile_idx == 1:
            profile = ScanProfile.COMMON
        elif profile_idx == 2:
            profile = ScanProfile.FULL
        else:
            port_str = self.input_ports.text().strip()
            if not port_str:
                QMessageBox.warning(self, "Error", "Please enter custom ports")
                return
            ports = self.scanner.parse_port_string(port_str)
            profile = ScanProfile.QUICK
        
        self.worker = PortScanWorker(self.scanner, host, ports, profile)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.log.connect(self._log)
        self.worker.start()
    
    def _start_nmap_scan(self, host: str):
        """Start Nmap scan"""
        scan_type = self.combo_nmap_type.currentData()
        ports = self.input_nmap_ports.text().strip() or None
        version_detect = self.chk_version.isChecked()
        
        self.progress_bar.setMaximum(0)  # Indeterminate
        
        self.worker = NmapScanWorker(
            self.nmap_scanner, host, ports, scan_type, version_detect
        )
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.log.connect(self._log)
        self.worker.start()
    
    def stop_scan(self):
        if self.radio_tcp.isChecked():
            self.scanner.stop()
        else:
            self.nmap_scanner.stop()
        
        if self.worker:
            self.worker.wait(1000)
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Stopped")
        self._log("Scan stopped by user")
    
    def _on_progress(self, completed: int, total: int, current_port: int):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(completed)
        self.lbl_status.setText(f"Scanning port: {current_port}")
    
    def _on_finished(self, results: list):
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        
        self.table.setRowCount(len(results))
        
        for i, port_result in enumerate(results):
            self.table.setItem(i, 0, QTableWidgetItem(str(port_result.port)))
            self.table.setItem(i, 1, QTableWidgetItem(port_result.service))
            
            state_item = QTableWidgetItem("✅ Open")
            state_item.setForeground(Qt.green)
            self.table.setItem(i, 2, state_item)
            
            self.table.setItem(i, 3, QTableWidgetItem(port_result.version or "-"))
            self.table.setItem(i, 4, QTableWidgetItem(port_result.banner or "-"))
        
        self.lbl_scanned.setText(f"Scanned: {self.progress_bar.maximum() if self.progress_bar.maximum() > 0 else 'N/A'}")
        self.lbl_open.setText(f"Open: {len(results)}")
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Complete")
    
    def _on_error(self, error: str):
        self._log(f"ERROR: {error}")
        QMessageBox.critical(self, "Scan Error", error)
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Error")
    
    def _clear_results(self):
        self.table.setRowCount(0)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.lbl_scanned.setText("Scanned: 0")
        self.lbl_open.setText("Open: 0")
        self.lbl_status.setText("Ready")
    
    def _log(self, message: str):
        self.log_text.append(message)
