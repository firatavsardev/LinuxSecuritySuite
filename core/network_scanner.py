"""
Network Scanner Module
Performs network discovery using ICMP ping and ARP scanning.
"""
import subprocess
import socket
import ipaddress
import platform
from dataclasses import dataclass
from typing import List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import time


@dataclass
class HostResult:
    """Network host scan result"""
    ip_address: str
    hostname: str
    is_alive: bool
    mac_address: Optional[str] = None
    response_time_ms: Optional[float] = None
    vendor: Optional[str] = None


class NetworkScanner:
    """
    Network scanner for host discovery.
    Supports ICMP ping sweep and ARP scanning.
    """
    
    def __init__(self, timeout: float = 1.0, max_threads: int = 50):
        """
        Initialize network scanner.
        
        Args:
            timeout: Ping timeout in seconds
            max_threads: Maximum concurrent threads
        """
        self.timeout = timeout
        self.max_threads = max_threads
        self._stop_flag = False
    
    def stop(self):
        """Stop ongoing scan"""
        self._stop_flag = True
    
    def ping_host(self, ip: str) -> HostResult:
        """
        Ping a single host to check if alive.
        
        Args:
            ip: IP address to ping
            
        Returns:
            HostResult with alive status
        """
        if self._stop_flag:
            return HostResult(ip_address=ip, hostname="", is_alive=False)
        
        try:
            start_time = time.time()
            
            # Cross-platform ping command
            if platform.system().lower() == 'windows':
                # Windows ping: -n for count, -w for timeout in ms
                cmd = ['ping', '-n', '1', '-w', str(int(self.timeout * 1000)), ip]
            else:
                # Linux/Unix ping: -c for count, -W for timeout in seconds
                cmd = ['ping', '-c', '1', '-W', str(int(self.timeout)), ip]

            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=self.timeout + 1
            )
            
            end_time = time.time()
            is_alive = result.returncode == 0
            
            hostname = ""
            response_time = None
            
            if is_alive:
                hostname = self._resolve_hostname(ip)
                
                # Parse response time from ping output
                output = result.stdout.decode()
                if 'time=' in output:
                    try:
                        time_str = output.split('time=')[1].split()[0]
                        response_time = float(time_str.replace('ms', ''))
                    except (IndexError, ValueError):
                        response_time = round((end_time - start_time) * 1000, 2)
            
            return HostResult(
                ip_address=ip,
                hostname=hostname,
                is_alive=is_alive,
                response_time_ms=response_time
            )
            
        except subprocess.TimeoutExpired:
            return HostResult(ip_address=ip, hostname="", is_alive=False)
        except Exception as e:
            return HostResult(ip_address=ip, hostname="", is_alive=False)
    
    def _resolve_hostname(self, ip: str) -> str:
        """Resolve IP to hostname"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except (socket.herror, socket.gaierror):
            return ""
    
    def scan_subnet(
        self, 
        subnet: str, 
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[HostResult]:
        """
        Scan a subnet for alive hosts.
        
        Args:
            subnet: Subnet in CIDR notation (e.g., "192.168.1.0/24")
            progress_callback: Optional callback(completed, total, current_ip)
            
        Returns:
            List of alive hosts
        """
        self._stop_flag = False
        
        try:
            network = ipaddress.ip_network(subnet, strict=False)
        except ValueError as e:
            raise ValueError(f"Invalid subnet format: {e}")
        
        hosts = list(network.hosts())
        total = len(hosts)
        results = []
        completed = 0
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {
                executor.submit(self.ping_host, str(ip)): str(ip) 
                for ip in hosts
            }
            
            for future in as_completed(futures):
                if self._stop_flag:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
                
                ip = futures[future]
                result = future.result()
                
                if result.is_alive:
                    results.append(result)
                
                completed += 1
                
                if progress_callback:
                    progress_callback(completed, total, ip)
        
        # Sort by IP address
        results.sort(key=lambda x: ipaddress.ip_address(x.ip_address))
        return results
    
    def scan_range(
        self, 
        start_ip: str, 
        end_ip: str,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> List[HostResult]:
        """
        Scan an IP range for alive hosts.
        
        Args:
            start_ip: Starting IP address
            end_ip: Ending IP address
            progress_callback: Optional callback
            
        Returns:
            List of alive hosts
        """
        self._stop_flag = False
        
        start = ipaddress.ip_address(start_ip)
        end = ipaddress.ip_address(end_ip)
        
        if start > end:
            start, end = end, start
        
        # Generate IP list
        hosts = []
        current = start
        while current <= end:
            hosts.append(str(current))
            current += 1
        
        total = len(hosts)
        results = []
        completed = 0
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {
                executor.submit(self.ping_host, ip): ip 
                for ip in hosts
            }
            
            for future in as_completed(futures):
                if self._stop_flag:
                    break
                
                ip = futures[future]
                result = future.result()
                
                if result.is_alive:
                    results.append(result)
                
                completed += 1
                
                if progress_callback:
                    progress_callback(completed, total, ip)
        
        results.sort(key=lambda x: ipaddress.ip_address(x.ip_address))
        return results
    
    def arp_scan(
        self, 
        interface: str = "eth0",
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> List[HostResult]:
        """
        Perform ARP scan (requires root/sudo and arp-scan installed).
        
        Args:
            interface: Network interface to use
            progress_callback: Optional status callback
            
        Returns:
            List of discovered hosts
        """
        try:
            if progress_callback:
                progress_callback("Starting ARP scan...")
            
            result = subprocess.run(
                ['sudo', 'arp-scan', '-l', '-I', interface],
                capture_output=True,
                timeout=60
            )
            
            if result.returncode != 0:
                # Try without sudo
                result = subprocess.run(
                    ['arp-scan', '-l', '-I', interface],
                    capture_output=True,
                    timeout=60
                )
            
            results = []
            for line in result.stdout.decode().split('\n'):
                parts = line.split('\t')
                if len(parts) >= 2:
                    try:
                        ipaddress.ip_address(parts[0].strip())
                        
                        ip = parts[0].strip()
                        mac = parts[1].strip() if len(parts) > 1 else None
                        vendor = parts[2].strip() if len(parts) > 2 else None
                        
                        results.append(HostResult(
                            ip_address=ip,
                            hostname=self._resolve_hostname(ip),
                            is_alive=True,
                            mac_address=mac,
                            vendor=vendor
                        ))
                        
                        if progress_callback:
                            progress_callback(f"Found: {ip}")
                            
                    except ValueError:
                        continue
            
            return results
            
        except FileNotFoundError:
            raise RuntimeError(
                "arp-scan is not installed. Install with: sudo apt install arp-scan"
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("ARP scan timed out")
    
    def get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "127.0.0.1"
    
    def get_default_subnet(self) -> str:
        """Get default subnet based on local IP"""
        local_ip = self.get_local_ip()
        # Assume /24 subnet
        parts = local_ip.split('.')
        parts[3] = '0'
        return f"{'.'.join(parts)}/24"
