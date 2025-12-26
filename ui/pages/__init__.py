"""
UI Pages Module Initialization
"""
from ui.pages.system_info_page import SystemInfoPage
from ui.pages.network_scan_page import NetworkScanPage
from ui.pages.port_scan_page import PortScanPage
from ui.pages.hydra_page import HydraPage
from ui.pages.crypto_page import CryptoPage

__all__ = [
    'SystemInfoPage',
    'NetworkScanPage', 
    'PortScanPage',
    'HydraPage',
    'CryptoPage'
]
