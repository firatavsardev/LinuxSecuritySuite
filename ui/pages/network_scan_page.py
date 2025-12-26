"""
Network Scan Page
Network discovery using ping sweep and ARP scanning.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QProgressBar, QTextEdit,
    QGroupBox, QComboBox, QSpinBox, QMessageBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ui.theme import THEME
from core.network_scanner import NetworkScanner, HostResult


class ScanWorker(QThread):
    """Background worker for network scanning"""
    progress = Signal(int, int, str)  # completed, total, current_ip
    result = Signal(object)  # HostResult
    finished = Signal(list)  # List of results
    error = Signal(str)
    log = Signal(str)
    
    def __init__(self, scanner: NetworkScanner, subnet: str):
        super().__init__()
        self.scanner = scanner
        self.subnet = subnet
    
    def run(self):
        try:
            self.log.emit(f"Starting scan of {self.subnet}...")
            
            results = self.scanner.scan_subnet(
                self.subnet,
                progress_callback=self._on_progress
            )
            
            self.log.emit(f"Scan complete. Found {len(results)} hosts.")
            self.finished.emit(results)
            
        except Exception as e:
            self.error.emit(str(e))
    
    def _on_progress(self, completed: int, total: int, current_ip: str):
        self.progress.emit(completed, total, current_ip)


class NetworkScanPage(QWidget):
    """Network scanning page"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scanner = NetworkScanner()
        self.worker = None
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup page UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Controls section
        controls = QGroupBox("SCAN CONFIGURATION")
        controls_layout = QGridLayout(controls)
        controls_layout.setSpacing(10)
        
        # Subnet input
        controls_layout.addWidget(QLabel("Target Subnet:"), 0, 0)
        self.input_subnet = QLineEdit()
        self.input_subnet.setPlaceholderText("e.g., 192.168.1.0/24")
        self.input_subnet.setText(self.scanner.get_default_subnet())
        controls_layout.addWidget(self.input_subnet, 0, 1)
        
        # Timeout
        controls_layout.addWidget(QLabel("Timeout (s):"), 0, 2)
        self.spin_timeout = QSpinBox()
        self.spin_timeout.setRange(1, 10)
        self.spin_timeout.setValue(1)
        controls_layout.addWidget(self.spin_timeout, 0, 3)
        
        # Threads
        controls_layout.addWidget(QLabel("Threads:"), 0, 4)
        self.spin_threads = QSpinBox()
        self.spin_threads.setRange(10, 200)
        self.spin_threads.setValue(50)
        controls_layout.addWidget(self.spin_threads, 0, 5)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.btn_scan = QPushButton("🔍 START SCAN")
        self.btn_scan.setProperty("class", "primary")
        self.btn_scan.clicked.connect(self._start_scan)
        
        self.btn_stop = QPushButton("⏹ STOP")
        self.btn_stop.setProperty("class", "danger")
        self.btn_stop.clicked.connect(self.stop_scan)
        self.btn_stop.setEnabled(False)
        
        self.btn_clear = QPushButton("🗑 CLEAR")
        self.btn_clear.clicked.connect(self._clear_results)
        
        btn_layout.addWidget(self.btn_scan)
        btn_layout.addWidget(self.btn_stop)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addStretch()
        
        controls_layout.addLayout(btn_layout, 1, 0, 1, 6)
        
        layout.addWidget(controls)
        
        # Progress section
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
        results_group = QGroupBox("DISCOVERED HOSTS")
        results_layout = QVBoxLayout(results_group)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "IP Address", "Hostname", "MAC Address", "Response (ms)", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        results_layout.addWidget(self.table)
        
        # Stats
        stats_layout = QHBoxLayout()
        self.lbl_total = QLabel("Total: 0")
        self.lbl_alive = QLabel("Alive: 0")
        stats_layout.addWidget(self.lbl_total)
        stats_layout.addWidget(self.lbl_alive)
        stats_layout.addStretch()
        results_layout.addLayout(stats_layout)
        
        layout.addWidget(results_group, 1)
        
        # Log section
        log_group = QGroupBox("SCAN LOG")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(100)
        self.log_text.setStyleSheet(f"""
            font-family: '{THEME["font_mono"]}';
            font-size: 11px;
        """)
        log_layout.addWidget(self.log_text)
        
        layout.addWidget(log_group)
    
    def _start_scan(self):
        """Start network scan"""
        subnet = self.input_subnet.text().strip()
        if not subnet:
            QMessageBox.warning(self, "Error", "Please enter a subnet")
            return
        
        # Update scanner settings
        self.scanner.timeout = self.spin_timeout.value()
        self.scanner.max_threads = self.spin_threads.value()
        
        # Clear previous results
        self.table.setRowCount(0)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        
        # Start worker
        self.worker = ScanWorker(self.scanner, subnet)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.log.connect(self._log)
        self.worker.start()
        
        self.btn_scan.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.lbl_status.setText("Scanning...")
    
    def stop_scan(self):
        """Stop ongoing scan"""
        self.scanner.stop()
        if self.worker:
            self.worker.wait(1000)
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Stopped")
        self._log("Scan stopped by user")
    
    def _on_progress(self, completed: int, total: int, current_ip: str):
        """Handle progress update"""
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(completed)
        self.lbl_status.setText(f"Scanning: {current_ip}")
    
    def _on_finished(self, results: list):
        """Handle scan completion"""
        self.table.setRowCount(len(results))
        
        for i, host in enumerate(results):
            self.table.setItem(i, 0, QTableWidgetItem(host.ip_address))
            self.table.setItem(i, 1, QTableWidgetItem(host.hostname or "-"))
            self.table.setItem(i, 2, QTableWidgetItem(host.mac_address or "-"))
            self.table.setItem(i, 3, QTableWidgetItem(
                f"{host.response_time_ms:.1f}" if host.response_time_ms else "-"
            ))
            
            status_item = QTableWidgetItem("✅ Alive")
            status_item.setForeground(Qt.green)
            self.table.setItem(i, 4, status_item)
        
        self.lbl_total.setText(f"Total Scanned: {self.progress_bar.maximum()}")
        self.lbl_alive.setText(f"Alive: {len(results)}")
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Complete")
    
    def _on_error(self, error: str):
        """Handle scan error"""
        self._log(f"ERROR: {error}")
        QMessageBox.critical(self, "Scan Error", error)
        
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Error")
    
    def _clear_results(self):
        """Clear all results"""
        self.table.setRowCount(0)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        self.lbl_total.setText("Total: 0")
        self.lbl_alive.setText("Alive: 0")
        self.lbl_status.setText("Ready")
    
    def _log(self, message: str):
        """Add log message"""
        self.log_text.append(message)
