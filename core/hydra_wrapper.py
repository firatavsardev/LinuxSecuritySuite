"""
Hydra Wrapper Module
GUI wrapper for THC Hydra password testing tool.

╔══════════════════════════════════════════════════════════════════╗
║  ⚠️  LEGAL DISCLAIMER - YASAL UYARI                              ║
╠══════════════════════════════════════════════════════════════════╣
║  This tool is for AUTHORIZED SECURITY TESTING ONLY.             ║
║  Bu araç YALNIZCA yetkili güvenlik testleri içindir.            ║
║                                                                  ║
║  Usage on systems without explicit permission is ILLEGAL.        ║
║  İzinsiz sistemlerde kullanım YASALARA AYKIRIDIR.               ║
╚══════════════════════════════════════════════════════════════════╝
"""
import subprocess
import shutil
import os
from dataclasses import dataclass
from typing import Optional, List, Callable
from enum import Enum


class HydraService(Enum):
    """Supported Hydra services"""
    SSH = "ssh"
    FTP = "ftp"
    TELNET = "telnet"
    HTTP_GET = "http-get"
    HTTP_POST = "http-post-form"
    HTTP_HEAD = "http-head"
    HTTPS_GET = "https-get"
    HTTPS_POST = "https-post-form"
    MYSQL = "mysql"
    POSTGRESQL = "postgres"
    MSSQL = "mssql"
    SMB = "smb"
    RDP = "rdp"
    VNC = "vnc"
    POP3 = "pop3"
    IMAP = "imap"
    SMTP = "smtp"
    LDAP = "ldap2"
    SNMP = "snmp"
    REDIS = "redis"
    MONGODB = "mongodb"


# Default ports for services
SERVICE_PORTS = {
    HydraService.SSH: 22,
    HydraService.FTP: 21,
    HydraService.TELNET: 23,
    HydraService.HTTP_GET: 80,
    HydraService.HTTP_POST: 80,
    HydraService.HTTP_HEAD: 80,
    HydraService.HTTPS_GET: 443,
    HydraService.HTTPS_POST: 443,
    HydraService.MYSQL: 3306,
    HydraService.POSTGRESQL: 5432,
    HydraService.MSSQL: 1433,
    HydraService.SMB: 445,
    HydraService.RDP: 3389,
    HydraService.VNC: 5900,
    HydraService.POP3: 110,
    HydraService.IMAP: 143,
    HydraService.SMTP: 25,
    HydraService.LDAP: 389,
    HydraService.SNMP: 161,
    HydraService.REDIS: 6379,
    HydraService.MONGODB: 27017,
}


@dataclass
class HydraConfig:
    """Hydra scan configuration"""
    target: str
    service: HydraService
    port: Optional[int] = None
    username: Optional[str] = None
    username_file: Optional[str] = None
    password: Optional[str] = None
    password_file: Optional[str] = None
    threads: int = 16
    timeout: int = 30
    exit_on_first: bool = True
    verbose: bool = True
    ssl: bool = False
    # HTTP specific
    http_path: str = "/"
    http_form_params: str = ""  # e.g., "user=^USER^&pass=^PASS^:F=incorrect"
    extra_params: str = ""


@dataclass
class HydraResult:
    """Single credential result from Hydra"""
    success: bool
    username: str
    password: str
    service: str
    target: str
    port: int


class HydraWrapper:
    """
    Wrapper for THC Hydra password testing tool.
    
    ⚠️ WARNING: This tool is for AUTHORIZED SECURITY TESTING ONLY.
    Unauthorized use is ILLEGAL and may result in criminal prosecution.
    
    ⚠️ UYARI: Bu araç YALNIZCA yetkili güvenlik testleri içindir.
    Yetkisiz kullanım YASALARA AYKIRIDIR ve cezai kovuşturmaya neden olabilir.
    """
    
    DISCLAIMER = """
╔══════════════════════════════════════════════════════════════════╗
║  ⚠️  LEGAL DISCLAIMER                                            ║
╠══════════════════════════════════════════════════════════════════╣
║  This tool must ONLY be used on:                                 ║
║  • Systems you own                                               ║
║  • Systems you have written authorization to test                ║
║  • Lab/training environments                                     ║
║                                                                  ║
║  Unauthorized use is ILLEGAL and punishable by law.              ║
║  The user accepts ALL responsibility for usage.                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
    
    def __init__(self):
        """Initialize Hydra wrapper"""
        self.hydra_path = self._find_hydra()
        self._process: Optional[subprocess.Popen] = None
        self._stop_flag = False
    
    def _find_hydra(self) -> Optional[str]:
        """Find Hydra executable in system PATH"""
        return shutil.which("hydra")
    
    def is_available(self) -> bool:
        """Check if Hydra is installed and available"""
        return self.hydra_path is not None
    
    def get_install_instructions(self) -> str:
        """Get installation instructions for Hydra"""
        return """
Hydra Installation Instructions:

Debian/Ubuntu:
    sudo apt update
    sudo apt install hydra

Fedora:
    sudo dnf install hydra

Arch Linux:
    sudo pacman -S hydra

From source:
    git clone https://github.com/vanhauser-thc/thc-hydra
    cd thc-hydra
    ./configure
    make
    sudo make install
"""
    
    def build_command(self, config: HydraConfig) -> List[str]:
        """
        Build Hydra command from configuration.
        
        Args:
            config: HydraConfig with scan parameters
            
        Returns:
            List of command arguments
        """
        if not self.is_available():
            raise RuntimeError("Hydra is not installed. " + self.get_install_instructions())
        
        cmd = [self.hydra_path]
        
        # Username options
        if config.username:
            cmd.extend(['-l', config.username])
        elif config.username_file:
            if not os.path.exists(config.username_file):
                raise FileNotFoundError(f"Username file not found: {config.username_file}")
            cmd.extend(['-L', config.username_file])
        else:
            raise ValueError("Either username or username_file must be specified")
        
        # Password options
        if config.password:
            cmd.extend(['-p', config.password])
        elif config.password_file:
            if not os.path.exists(config.password_file):
                raise FileNotFoundError(f"Password file not found: {config.password_file}")
            cmd.extend(['-P', config.password_file])
        else:
            raise ValueError("Either password or password_file must be specified")
        
        # Thread count
        cmd.extend(['-t', str(config.threads)])
        
        # Timeout
        cmd.extend(['-w', str(config.timeout)])
        
        # Exit on first found
        if config.exit_on_first:
            cmd.append('-f')
        
        # Verbose output
        if config.verbose:
            cmd.append('-V')
        
        # SSL
        if config.ssl:
            cmd.append('-S')
        
        # Target and port
        port = config.port or SERVICE_PORTS.get(config.service, 0)
        if port:
            cmd.extend(['-s', str(port)])
        
        cmd.append(config.target)
        
        # Service
        service_str = config.service.value
        
        # HTTP form handling
        if config.service in [HydraService.HTTP_POST, HydraService.HTTPS_POST]:
            if config.http_form_params:
                service_str = f"{config.service.value}:{config.http_path}:{config.http_form_params}"
            else:
                service_str = f"{config.service.value}:{config.http_path}"
        elif config.service in [HydraService.HTTP_GET, HydraService.HTTPS_GET, HydraService.HTTP_HEAD]:
            service_str = f"{config.service.value}:{config.http_path}"
        
        cmd.append(service_str)
        
        # Extra parameters
        if config.extra_params:
            cmd.extend(config.extra_params.split())
        
        return cmd
    
    def get_command_string(self, config: HydraConfig) -> str:
        """Get command as string for display"""
        return ' '.join(self.build_command(config))
    
    def stop(self):
        """Stop running Hydra process"""
        self._stop_flag = True
        if self._process:
            self._process.terminate()
    
    def run(
        self, 
        config: HydraConfig,
        output_callback: Optional[Callable[[str], None]] = None,
        result_callback: Optional[Callable[[HydraResult], None]] = None
    ) -> List[HydraResult]:
        """
        Run Hydra with given configuration.
        
        Args:
            config: HydraConfig with scan parameters
            output_callback: Called with each output line
            result_callback: Called when a credential is found
            
        Returns:
            List of found credentials
        """
        self._stop_flag = False
        cmd = self.build_command(config)
        results = []
        
        port = config.port or SERVICE_PORTS.get(config.service, 0)
        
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
                
                # Parse successful results
                # Format: [22][ssh] host: 192.168.1.1   login: admin   password: secret
                if 'host:' in line and 'login:' in line and 'password:' in line:
                    try:
                        # Extract values
                        parts = line.split()
                        
                        host_idx = -1
                        login_idx = -1
                        pass_idx = -1
                        
                        for i, part in enumerate(parts):
                            if part == 'host:':
                                host_idx = i + 1
                            elif part == 'login:':
                                login_idx = i + 1
                            elif part == 'password:':
                                pass_idx = i + 1
                        
                        if host_idx > 0 and login_idx > 0 and pass_idx > 0:
                            result = HydraResult(
                                success=True,
                                target=parts[host_idx],
                                username=parts[login_idx],
                                password=parts[pass_idx],
                                service=config.service.value,
                                port=port
                            )
                            results.append(result)
                            
                            if result_callback:
                                result_callback(result)
                                
                    except (ValueError, IndexError):
                        continue
            
            self._process.wait()
            
        except Exception as e:
            if output_callback:
                output_callback(f"Error: {str(e)}")
        finally:
            self._process = None
        
        return results
    
    def validate_config(self, config: HydraConfig) -> List[str]:
        """
        Validate configuration and return list of errors.
        
        Args:
            config: Configuration to validate
            
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        if not config.target:
            errors.append("Target is required")
        
        if not config.username and not config.username_file:
            errors.append("Username or username file is required")
        
        if config.username_file and not os.path.exists(config.username_file):
            errors.append(f"Username file not found: {config.username_file}")
        
        if not config.password and not config.password_file:
            errors.append("Password or password file is required")
        
        if config.password_file and not os.path.exists(config.password_file):
            errors.append(f"Password file not found: {config.password_file}")
        
        if config.threads < 1 or config.threads > 64:
            errors.append("Threads must be between 1 and 64")
        
        if config.timeout < 1 or config.timeout > 300:
            errors.append("Timeout must be between 1 and 300 seconds")
        
        return errors
