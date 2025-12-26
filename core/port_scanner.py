"""
Port Scanner Module
TCP Connect port scanner with service detection and Nmap integration.
"""
import socket
import subprocess
import shutil
import re
from dataclasses import dataclass
from typing import List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from enum import Enum


# Common service names by port
COMMON_SERVICES = {
    20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 67: "DHCP", 68: "DHCP", 69: "TFTP", 80: "HTTP",
    110: "POP3", 119: "NNTP", 123: "NTP", 135: "MSRPC", 137: "NetBIOS",
    138: "NetBIOS", 139: "NetBIOS", 143: "IMAP", 161: "SNMP", 162: "SNMP",
    389: "LDAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 514: "Syslog",
    515: "LPD", 587: "SMTP", 631: "IPP", 636: "LDAPS", 993: "IMAPS",
    995: "POP3S", 1080: "SOCKS", 1433: "MSSQL", 1434: "MSSQL",
    1521: "Oracle", 1723: "PPTP", 2049: "NFS", 3306: "MySQL",
    3389: "RDP", 3690: "SVN", 5060: "SIP", 5432: "PostgreSQL",
    5900: "VNC", 5901: "VNC", 6379: "Redis", 6667: "IRC",
    8000: "HTTP-Alt", 8080: "HTTP-Proxy", 8443: "HTTPS-Alt",
    8888: "HTTP-Alt", 9000: "HTTP-Alt", 9090: "HTTP-Alt",
    9200: "Elasticsearch", 11211: "Memcached", 27017: "MongoDB",
    27018: "MongoDB", 28017: "MongoDB"
}


class ScanProfile(Enum):
    """Predefined scan profiles"""
    QUICK = "quick"      # Top 20 common ports
    COMMON = "common"    # Top 100 ports + common services
    FULL = "full"        # All 65535 ports


class NmapScanType(Enum):
    """Nmap scan types"""
    CONNECT = "-sT"      # TCP Connect (no root needed)
    SYN = "-sS"          # SYN Stealth (requires root)
    UDP = "-sU"          # UDP scan (requires root)
    VERSION = "-sV"      # Version detection
    AGGRESSIVE = "-A"    # Aggressive (OS, version, scripts)


# Port lists for profiles
QUICK_PORTS = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995, 1723, 3306, 3389, 5900, 8080]

COMMON_PORTS = [
    20, 21, 22, 23, 25, 53, 67, 68, 69, 80, 110, 111, 119, 123, 135, 137, 138, 139,
    143, 161, 162, 179, 194, 389, 443, 445, 465, 514, 515, 587, 631, 636, 993, 995,
    1080, 1433, 1434, 1521, 1723, 2049, 2121, 3000, 3306, 3389, 3690, 4443, 5000,
    5060, 5432, 5900, 5901, 6000, 6379, 6667, 8000, 8080, 8081, 8443, 8888, 9000,
    9090, 9200, 9300, 10000, 11211, 27017
]


@dataclass
class PortResult:
    """Port scan result"""
    port: int
    is_open: bool
    service: str
    banner: Optional[str] = None
    version: Optional[str] = None
    state: str = "open"


class PortScanner:
    """
    TCP Connect port scanner.
    Scans ports by attempting TCP connections.
    """
    
    def __init__(
        self, 
        timeout: float = 1.0, 
        max_threads: int = 100,
        grab_banner: bool = False
    ):
        self.timeout = timeout
        self.max_threads = max_threads
        self.grab_banner = grab_banner
        self._stop_flag = False
    
    def stop(self):
        """Stop ongoing scan"""
        self._stop_flag = True
    
    def scan_port(self, host: str, port: int) -> PortResult:
        if self._stop_flag:
            return PortResult(port=port, is_open=False, service="")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((host, port))
            
            if result == 0:
                banner = None
                if self.grab_banner:
                    banner = self._grab_banner(sock, port)
                sock.close()
                return PortResult(
                    port=port,
                    is_open=True,
                    service=COMMON_SERVICES.get(port, "Unknown"),
                    banner=banner
                )
            else:
                sock.close()
                return PortResult(port=port, is_open=False, service="")
                
        except Exception:
            return PortResult(port=port, is_open=False, service="")
    
    def _grab_banner(self, sock: socket.socket, port: int) -> Optional[str]:
        try:
            if port in [80, 8080, 8000, 8443, 443]:
                sock.send(b'HEAD / HTTP/1.0\r\n\r\n')
            elif port in [21, 22, 25, 110, 143]:
                pass
            else:
                sock.send(b'\r\n')
            sock.settimeout(2)
            banner = sock.recv(1024).decode('utf-8', errors='ignore')
            return banner.strip()[:200] if banner else None
        except Exception:
            return None
    
    def scan_host(
        self,
        host: str,
        ports: List[int] = None,
        profile: ScanProfile = ScanProfile.QUICK,
        progress_callback: Optional[Callable[[int, int, int], None]] = None
    ) -> List[PortResult]:
        self._stop_flag = False
        
        try:
            socket.gethostbyname(host)
        except socket.gaierror:
            raise ValueError(f"Cannot resolve hostname: {host}")
        
        if ports:
            target_ports = ports
        elif profile == ScanProfile.QUICK:
            target_ports = QUICK_PORTS
        elif profile == ScanProfile.COMMON:
            target_ports = COMMON_PORTS
        else:
            target_ports = list(range(1, 65536))
        
        total = len(target_ports)
        results = []
        completed = 0
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {
                executor.submit(self.scan_port, host, port): port 
                for port in target_ports
            }
            
            for future in as_completed(futures):
                if self._stop_flag:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
                
                port = futures[future]
                result = future.result()
                
                if result.is_open:
                    results.append(result)
                
                completed += 1
                if progress_callback:
                    progress_callback(completed, total, port)
        
        results.sort(key=lambda x: x.port)
        return results
    
    def parse_port_string(self, port_str: str) -> List[int]:
        ports = []
        port_str = port_str.strip()
        
        if not port_str:
            return QUICK_PORTS
        
        for part in port_str.split(','):
            part = part.strip()
            if '-' in part:
                try:
                    start, end = map(int, part.split('-'))
                    if start > end:
                        start, end = end, start
                    if start < 1:
                        start = 1
                    if end > 65535:
                        end = 65535
                    ports.extend(range(start, end + 1))
                except ValueError:
                    continue
            else:
                try:
                    port = int(part)
                    if 1 <= port <= 65535:
                        ports.append(port)
                except ValueError:
                    continue
        
        return sorted(list(set(ports)))
    
    def get_service_name(self, port: int) -> str:
        return COMMON_SERVICES.get(port, "Unknown")


class NmapScanner:
    """
    Nmap-based port scanner for advanced scanning.
    Requires nmap to be installed on the system.
    """
    
    def __init__(self):
        self.nmap_path = self._find_nmap()
        self._process: Optional[subprocess.Popen] = None
        self._stop_flag = False
    
    def _find_nmap(self) -> Optional[str]:
        """Find nmap executable"""
        return shutil.which("nmap")
    
    def is_available(self) -> bool:
        """Check if nmap is installed"""
        return self.nmap_path is not None
    
    def get_install_instructions(self) -> str:
        return """
Nmap Installation:

Windows:
    Download from: https://nmap.org/download.html
    Or: choco install nmap

Linux (Debian/Ubuntu):
    sudo apt install nmap

Linux (Fedora):
    sudo dnf install nmap

macOS:
    brew install nmap
"""
    
    def stop(self):
        """Stop running scan"""
        self._stop_flag = True
        if self._process:
            self._process.terminate()
    
    def scan(
        self,
        target: str,
        ports: str = None,
        scan_type: NmapScanType = NmapScanType.CONNECT,
        version_detection: bool = False,
        os_detection: bool = False,
        output_callback: Optional[Callable[[str], None]] = None
    ) -> List[PortResult]:
        """
        Run nmap scan.
        
        Args:
            target: Target IP or hostname
            ports: Port specification (e.g., "22,80,443" or "1-1000")
            scan_type: Type of scan
            version_detection: Enable version detection (-sV)
            os_detection: Enable OS detection (-O, requires root)
            output_callback: Called with each output line
            
        Returns:
            List of PortResult for open ports
        """
        if not self.is_available():
            raise RuntimeError("Nmap not installed. " + self.get_install_instructions())
        
        self._stop_flag = False
        
        # Build command
        cmd = [self.nmap_path]
        cmd.append(scan_type.value)
        
        if version_detection:
            cmd.append("-sV")
        
        if os_detection:
            cmd.append("-O")
        
        if ports:
            cmd.extend(["-p", ports])
        
        # Output format for easier parsing
        cmd.append("-oG")
        cmd.append("-")  # Output to stdout
        
        cmd.append(target)
        
        if output_callback:
            output_callback(f"Running: {' '.join(cmd)}")
        
        results = []
        
        try:
            self._process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            for line in self._process.stdout:
                if self._stop_flag:
                    self._process.terminate()
                    break
                
                line = line.strip()
                
                if output_callback:
                    output_callback(line)
                
                # Parse grepable output
                # Format: Host: 192.168.1.1 () Ports: 22/open/tcp//ssh//, 80/open/tcp//http//
                if line.startswith("Host:") and "Ports:" in line:
                    ports_section = line.split("Ports:")[1].strip()
                    port_entries = ports_section.split(",")
                    
                    for entry in port_entries:
                        entry = entry.strip()
                        if not entry:
                            continue
                        
                        parts = entry.split("/")
                        if len(parts) >= 3:
                            try:
                                port_num = int(parts[0])
                                state = parts[1]
                                protocol = parts[2]
                                service = parts[4] if len(parts) > 4 else ""
                                version = parts[6] if len(parts) > 6 else ""
                                
                                if state == "open":
                                    results.append(PortResult(
                                        port=port_num,
                                        is_open=True,
                                        service=service or COMMON_SERVICES.get(port_num, "Unknown"),
                                        version=version if version else None,
                                        state=state
                                    ))
                            except (ValueError, IndexError):
                                continue
            
            self._process.wait()
            
        except Exception as e:
            if output_callback:
                output_callback(f"Error: {str(e)}")
        finally:
            self._process = None
        
        results.sort(key=lambda x: x.port)
        return results
    
    def quick_scan(
        self, 
        target: str,
        output_callback: Optional[Callable[[str], None]] = None
    ) -> List[PortResult]:
        """Quick scan of common ports"""
        return self.scan(
            target, 
            ports="21,22,23,25,53,80,110,143,443,445,3306,3389,5900,8080",
            output_callback=output_callback
        )
    
    def full_scan(
        self,
        target: str,
        output_callback: Optional[Callable[[str], None]] = None
    ) -> List[PortResult]:
        """Full port scan with version detection"""
        return self.scan(
            target,
            ports="1-65535",
            version_detection=True,
            output_callback=output_callback
        )

