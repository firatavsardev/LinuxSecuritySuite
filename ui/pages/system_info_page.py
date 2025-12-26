"""
System Information Page
Displays comprehensive system information with export capabilities.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QFileDialog, QMessageBox, QGroupBox,
    QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from ui.theme import THEME
from core.system_info import SystemInfoEngine


class InfoCard(QFrame):
    """Reusable information card widget"""
    
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setProperty("class", "card")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Title
        title_label = QLabel(title)
        title_label.setProperty("class", "section")
        layout.addWidget(title_label)
        
        # Content layout
        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(8)
        layout.addLayout(self.content_layout)
    
    def add_row(self, label: str, value: str):
        """Add a label-value row"""
        row = QHBoxLayout()
        
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color: {THEME['text_sec']};")
        lbl.setFixedWidth(150)
        
        val = QLabel(str(value))
        val.setStyleSheet(f"color: {THEME['text_main']}; font-weight: 500;")
        val.setWordWrap(True)
        
        row.addWidget(lbl)
        row.addWidget(val, 1)
        
        self.content_layout.addLayout(row)
        return val  # Return value label for updates
    
    def clear(self):
        """Clear all content rows"""
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())
    
    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()


class GaugeWidget(QFrame):
    """Simple gauge/meter widget"""
    
    def __init__(self, title: str, suffix: str = "%", parent=None):
        super().__init__(parent)
        self.setProperty("class", "card")
        self.setFixedSize(180, 120)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(5)
        
        # Title
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet(f"color: {THEME['text_sec']}; font-size: 11px;")
        self.title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_label)
        
        # Value
        self.value_label = QLabel("0" + suffix)
        self.value_label.setStyleSheet(f"""
            color: {THEME['accent']};
            font-size: 28px;
            font-weight: bold;
        """)
        self.value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.value_label)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(8)
        layout.addWidget(self.progress)
        
        self.suffix = suffix
    
    def set_value(self, value: float, max_value: float = 100):
        """Update gauge value"""
        self.value_label.setText(f"{value:.1f}{self.suffix}")
        percent = min(100, (value / max_value) * 100) if max_value > 0 else 0
        self.progress.setValue(int(percent))


class SystemInfoPage(QWidget):
    """System information display page"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine = SystemInfoEngine()
        self._setup_ui()
        self.refresh_data()
    
    def _setup_ui(self):
        """Setup page UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Top section - Gauges
        gauges_frame = QFrame()
        gauges_layout = QHBoxLayout(gauges_frame)
        gauges_layout.setContentsMargins(0, 0, 0, 0)
        gauges_layout.setSpacing(15)
        
        self.gauge_cpu = GaugeWidget("CPU USAGE")
        self.gauge_memory = GaugeWidget("MEMORY")
        self.gauge_disk = GaugeWidget("DISK")
        
        gauges_layout.addWidget(self.gauge_cpu)
        gauges_layout.addWidget(self.gauge_memory)
        gauges_layout.addWidget(self.gauge_disk)
        gauges_layout.addStretch()
        
        # Export buttons
        export_frame = QFrame()
        export_layout = QHBoxLayout(export_frame)
        export_layout.setContentsMargins(0, 0, 0, 0)
        
        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.refresh_data)
        
        btn_export_json = QPushButton("📄 Export JSON")
        btn_export_json.clicked.connect(self._export_json)
        
        btn_export_txt = QPushButton("📝 Export TXT")
        btn_export_txt.clicked.connect(self._export_txt)
        
        export_layout.addWidget(btn_refresh)
        export_layout.addWidget(btn_export_json)
        export_layout.addWidget(btn_export_txt)
        export_layout.addStretch()
        
        gauges_layout.addWidget(export_frame)
        layout.addWidget(gauges_frame)
        
        # Info cards grid
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)
        
        # Left column
        left_col = QVBoxLayout()
        left_col.setSpacing(15)
        
        self.card_os = InfoCard("OPERATING SYSTEM")
        self.card_cpu = InfoCard("PROCESSOR")
        left_col.addWidget(self.card_os)
        left_col.addWidget(self.card_cpu)
        left_col.addStretch()
        
        # Right column
        right_col = QVBoxLayout()
        right_col.setSpacing(15)
        
        self.card_memory = InfoCard("MEMORY")
        self.card_network = InfoCard("NETWORK INTERFACES")
        right_col.addWidget(self.card_memory)
        right_col.addWidget(self.card_network)
        right_col.addStretch()
        
        cards_layout.addLayout(left_col, 1)
        cards_layout.addLayout(right_col, 1)
        
        layout.addLayout(cards_layout, 1)
        
        # Disk table
        disk_group = QGroupBox("DISK PARTITIONS")
        disk_layout = QVBoxLayout(disk_group)
        
        self.disk_table = QTableWidget()
        self.disk_table.setColumnCount(6)
        self.disk_table.setHorizontalHeaderLabels([
            "Device", "Mount Point", "Filesystem", "Total", "Used", "Usage"
        ])
        self.disk_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.disk_table.setAlternatingRowColors(True)
        self.disk_table.setMaximumHeight(150)
        disk_layout.addWidget(self.disk_table)
        
        layout.addWidget(disk_group)
    
    def refresh_data(self):
        """Refresh all system information"""
        try:
            # OS Info
            os_info = self.engine.get_os_info()
            self.card_os.clear()
            self.card_os.add_row("Distribution:", os_info.distro or os_info.os_name)
            self.card_os.add_row("Kernel:", os_info.kernel)
            self.card_os.add_row("Architecture:", os_info.architecture)
            self.card_os.add_row("Hostname:", os_info.hostname)
            self.card_os.add_row("Uptime:", self.engine.get_uptime())
            
            # CPU Info
            cpu_info = self.engine.get_cpu_info()
            self.card_cpu.clear()
            self.card_cpu.add_row("Model:", cpu_info.model[:50] + "..." if len(cpu_info.model) > 50 else cpu_info.model)
            self.card_cpu.add_row("Cores:", f"{cpu_info.cores_physical} physical, {cpu_info.cores_logical} logical")
            freq_val = f"{cpu_info.frequency_mhz:.0f} MHz" if cpu_info.frequency_mhz else "N/A"
            self.card_cpu.add_row("Frequency:", freq_val)
            self.card_cpu.add_row("Usage:", f"{cpu_info.usage_percent}%")
            
            self.gauge_cpu.set_value(cpu_info.usage_percent)
            
            # Memory Info
            mem_info = self.engine.get_memory_info()
            self.card_memory.clear()
            self.card_memory.add_row("Total:", f"{mem_info.total_gb:.2f} GB")
            self.card_memory.add_row("Used:", f"{mem_info.used_gb:.2f} GB")
            self.card_memory.add_row("Available:", f"{mem_info.available_gb:.2f} GB")
            self.card_memory.add_row("Usage:", f"{mem_info.percent_used}%")
            
            self.gauge_memory.set_value(mem_info.percent_used)
            
            # Network Info
            net_info = self.engine.get_network_interfaces()
            self.card_network.clear()
            for iface in net_info[:5]:  # Limit to 5 interfaces
                status = "🟢" if iface.is_up else "🔴"
                self.card_network.add_row(
                    f"{status} {iface.name}:",
                    f"{iface.ip_address or 'No IP'}"
                )
            
            # Disk Info
            disk_info = self.engine.get_disk_info()
            self.disk_table.setRowCount(len(disk_info))
            
            total_used = 0
            total_size = 0
            
            for i, disk in enumerate(disk_info):
                self.disk_table.setItem(i, 0, QTableWidgetItem(disk.device))
                self.disk_table.setItem(i, 1, QTableWidgetItem(disk.mount_point))
                self.disk_table.setItem(i, 2, QTableWidgetItem(disk.filesystem))
                self.disk_table.setItem(i, 3, QTableWidgetItem(f"{disk.total_gb:.1f} GB"))
                self.disk_table.setItem(i, 4, QTableWidgetItem(f"{disk.used_gb:.1f} GB"))
                self.disk_table.setItem(i, 5, QTableWidgetItem(f"{disk.percent_used}%"))
                
                total_used += disk.used_gb
                total_size += disk.total_gb
            
            if total_size > 0:
                self.gauge_disk.set_value((total_used / total_size) * 100)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to refresh data: {e}")
    
    def _export_json(self):
        """Export to JSON file"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export JSON", "system_report.json", "JSON Files (*.json)"
        )
        if filepath:
            try:
                self.engine.export_to_json(filepath)
                QMessageBox.information(self, "Success", f"Exported to {filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Export failed: {e}")
    
    def _export_txt(self):
        """Export to TXT file"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export TXT", "system_report.txt", "Text Files (*.txt)"
        )
        if filepath:
            try:
                self.engine.export_to_txt(filepath)
                QMessageBox.information(self, "Success", f"Exported to {filepath}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Export failed: {e}")
