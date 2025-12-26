"""
System Information Engine
Collects comprehensive system information for Linux systems.
"""
import platform
import psutil
import socket
import os
import json
from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime


@dataclass
class SystemInfo:
    """Operating system information"""
    os_name: str
    os_version: str
    kernel: str
    architecture: str
    hostname: str
    distro: str = ""


@dataclass
class CPUInfo:
    """CPU information"""
    model: str
    cores_physical: int
    cores_logical: int
    frequency_mhz: float
    usage_percent: float


@dataclass
class MemoryInfo:
    """Memory/RAM information"""
    total_gb: float
    used_gb: float
    available_gb: float
    percent_used: float


@dataclass
class DiskInfo:
    """Disk partition information"""
    device: str
    mount_point: str
    filesystem: str
    total_gb: float
    used_gb: float
    free_gb: float
    percent_used: float


@dataclass
class NetworkInterface:
    """Network interface information"""
    name: str
    ip_address: str
    mac_address: str
    is_up: bool
    speed_mbps: int = 0


@dataclass
class ProcessInfo:
    """Running process information"""
    pid: int
    name: str
    username: str
    cpu_percent: float
    memory_percent: float
    status: str


class SystemInfoEngine:
    """
    System information collection engine.
    Gathers hardware, OS, and network information.
    """
    
    def get_os_info(self) -> SystemInfo:
        """Get operating system information"""
        distro = ""
        # Try to get Linux distribution info
        try:
            with open('/etc/os-release', 'r') as f:
                for line in f:
                    if line.startswith('PRETTY_NAME='):
                        distro = line.split('=')[1].strip().strip('"')
                        break
        except FileNotFoundError:
            distro = platform.system()
        
        return SystemInfo(
            os_name=platform.system(),
            os_version=platform.version(),
            kernel=platform.release(),
            architecture=platform.machine(),
            hostname=socket.gethostname(),
            distro=distro
        )
    
    def get_cpu_info(self) -> CPUInfo:
        """Get CPU information"""
        freq = psutil.cpu_freq()
        
        # Try to get CPU model from /proc/cpuinfo on Linux
        model = platform.processor()
        try:
            with open('/proc/cpuinfo', 'r') as f:
                for line in f:
                    if 'model name' in line:
                        model = line.split(':')[1].strip()
                        break
        except FileNotFoundError:
            pass
        
        return CPUInfo(
            model=model,
            cores_physical=psutil.cpu_count(logical=False) or 1,
            cores_logical=psutil.cpu_count(logical=True) or 1,
            frequency_mhz=freq.current if freq else 0,
            usage_percent=psutil.cpu_percent(interval=0.5)
        )
    
    def get_memory_info(self) -> MemoryInfo:
        """Get memory/RAM information"""
        mem = psutil.virtual_memory()
        return MemoryInfo(
            total_gb=round(mem.total / (1024**3), 2),
            used_gb=round(mem.used / (1024**3), 2),
            available_gb=round(mem.available / (1024**3), 2),
            percent_used=mem.percent
        )
    
    def get_disk_info(self) -> List[DiskInfo]:
        """Get disk partition information"""
        disks = []
        for partition in psutil.disk_partitions():
            # Skip special filesystems
            if partition.fstype in ('squashfs', 'tmpfs', 'devtmpfs'):
                continue
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append(DiskInfo(
                    device=partition.device,
                    mount_point=partition.mountpoint,
                    filesystem=partition.fstype,
                    total_gb=round(usage.total / (1024**3), 2),
                    used_gb=round(usage.used / (1024**3), 2),
                    free_gb=round(usage.free / (1024**3), 2),
                    percent_used=usage.percent
                ))
            except (PermissionError, OSError):
                continue
        return disks
    
    def get_network_interfaces(self) -> List[NetworkInterface]:
        """Get network interface information"""
        interfaces = []
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        for iface, addr_list in addrs.items():
            # Skip loopback
            if iface == 'lo':
                continue
                
            ip = ""
            mac = ""
            for addr in addr_list:
                if addr.family == socket.AF_INET:
                    ip = addr.address
                elif addr.family == psutil.AF_LINK:
                    mac = addr.address
            
            iface_stats = stats.get(iface)
            interfaces.append(NetworkInterface(
                name=iface,
                ip_address=ip,
                mac_address=mac,
                is_up=iface_stats.isup if iface_stats else False,
                speed_mbps=iface_stats.speed if iface_stats else 0
            ))
        return interfaces
    
    def get_top_processes(self, limit: int = 10) -> List[ProcessInfo]:
        """Get top processes by CPU usage"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'status']):
            try:
                info = proc.info
                processes.append(ProcessInfo(
                    pid=info['pid'],
                    name=info['name'] or 'Unknown',
                    username=info['username'] or 'Unknown',
                    cpu_percent=info['cpu_percent'] or 0,
                    memory_percent=round(info['memory_percent'] or 0, 2),
                    status=info['status'] or 'Unknown'
                ))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Sort by CPU usage and return top N
        processes.sort(key=lambda x: x.cpu_percent, reverse=True)
        return processes[:limit]
    
    def get_uptime(self) -> str:
        """Get system uptime"""
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        days = uptime.days
        hours, remainder = divmod(uptime.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        return f"{days}d {hours}h {minutes}m"
    
    def get_all_info(self) -> dict:
        """Get all system information as a dictionary"""
        return {
            "timestamp": datetime.now().isoformat(),
            "system": asdict(self.get_os_info()),
            "cpu": asdict(self.get_cpu_info()),
            "memory": asdict(self.get_memory_info()),
            "disks": [asdict(d) for d in self.get_disk_info()],
            "network": [asdict(n) for n in self.get_network_interfaces()],
            "uptime": self.get_uptime()
        }
    
    def export_to_json(self, filepath: str) -> None:
        """Export all information to JSON file"""
        data = self.get_all_info()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def export_to_txt(self, filepath: str) -> None:
        """Export all information to formatted text file"""
        info = self.get_all_info()
        
        lines = [
            "=" * 60,
            "LINUX SECURITY SUITE - SYSTEM REPORT",
            f"Generated: {info['timestamp']}",
            "=" * 60,
            "",
            "OPERATING SYSTEM",
            "-" * 40,
            f"  Distribution: {info['system']['distro']}",
            f"  Kernel: {info['system']['kernel']}",
            f"  Architecture: {info['system']['architecture']}",
            f"  Hostname: {info['system']['hostname']}",
            f"  Uptime: {info['uptime']}",
            "",
            "CPU",
            "-" * 40,
            f"  Model: {info['cpu']['model']}",
            f"  Cores: {info['cpu']['cores_physical']} physical, {info['cpu']['cores_logical']} logical",
            f"  Frequency: {info['cpu']['frequency_mhz']:.0f} MHz",
            f"  Usage: {info['cpu']['usage_percent']}%",
            "",
            "MEMORY",
            "-" * 40,
            f"  Total: {info['memory']['total_gb']} GB",
            f"  Used: {info['memory']['used_gb']} GB ({info['memory']['percent_used']}%)",
            f"  Available: {info['memory']['available_gb']} GB",
            "",
            "DISKS",
            "-" * 40,
        ]
        
        for disk in info['disks']:
            lines.extend([
                f"  {disk['device']} -> {disk['mount_point']}",
                f"    Type: {disk['filesystem']}",
                f"    Size: {disk['total_gb']} GB, Used: {disk['used_gb']} GB ({disk['percent_used']}%)",
            ])
        
        lines.extend(["", "NETWORK INTERFACES", "-" * 40])
        for net in info['network']:
            status = "UP" if net['is_up'] else "DOWN"
            lines.append(f"  {net['name']}: {net['ip_address']} ({net['mac_address']}) [{status}]")
        
        lines.append("\n" + "=" * 60)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
