"""
Cryptographic Tools Engine
Provides encoding, hashing, and encryption utilities.
"""
import base64
import hashlib
import os
from dataclasses import dataclass
from typing import Tuple, Optional
from urllib.parse import quote, unquote

# Try to import cryptography library
try:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


@dataclass
class RSAKeyPair:
    """RSA key pair container"""
    private_key_pem: str
    public_key_pem: str
    key_size: int


class CryptoEngine:
    """
    Cryptographic tools for encoding, hashing, and encryption.
    Provides a unified interface for common crypto operations.
    """
    
    def __init__(self):
        """Initialize crypto engine"""
        self._crypto_available = CRYPTO_AVAILABLE
    
    @property
    def advanced_crypto_available(self) -> bool:
        """Check if advanced crypto (RSA, AES) is available"""
        return self._crypto_available
    
    # ==================== BASE64 ====================
    
    def base64_encode(self, text: str) -> str:
        """
        Encode text to Base64.
        
        Args:
            text: Plain text to encode
            
        Returns:
            Base64 encoded string
        """
        return base64.b64encode(text.encode('utf-8')).decode('utf-8')
    
    def base64_decode(self, encoded: str) -> str:
        """
        Decode Base64 to text.
        
        Args:
            encoded: Base64 encoded string
            
        Returns:
            Decoded plain text
            
        Raises:
            ValueError: If input is not valid Base64
        """
        try:
            # Handle URL-safe base64
            encoded = encoded.replace('-', '+').replace('_', '/')
            # Add padding if needed
            padding_needed = len(encoded) % 4
            if padding_needed:
                encoded += '=' * (4 - padding_needed)
            return base64.b64decode(encoded).decode('utf-8')
        except Exception as e:
            raise ValueError(f"Invalid Base64 string: {e}")
    
    # ==================== HEX ====================
    
    def hex_encode(self, text: str) -> str:
        """
        Encode text to hexadecimal.
        
        Args:
            text: Plain text to encode
            
        Returns:
            Hex encoded string
        """
        return text.encode('utf-8').hex()
    
    def hex_decode(self, hex_str: str) -> str:
        """
        Decode hexadecimal to text.
        
        Args:
            hex_str: Hex encoded string
            
        Returns:
            Decoded plain text
            
        Raises:
            ValueError: If input is not valid hex
        """
        try:
            # Remove common prefixes
            hex_str = hex_str.strip().lower()
            if hex_str.startswith('0x'):
                hex_str = hex_str[2:]
            # Remove spaces
            hex_str = hex_str.replace(' ', '')
            return bytes.fromhex(hex_str).decode('utf-8')
        except Exception as e:
            raise ValueError(f"Invalid hex string: {e}")
    
    # ==================== URL ENCODING ====================
    
    def url_encode(self, text: str) -> str:
        """
        URL encode text.
        
        Args:
            text: Plain text to encode
            
        Returns:
            URL encoded string
        """
        return quote(text, safe='')
    
    def url_decode(self, encoded: str) -> str:
        """
        Decode URL encoded text.
        
        Args:
            encoded: URL encoded string
            
        Returns:
            Decoded plain text
        """
        return unquote(encoded)
    
    # ==================== HASH FUNCTIONS ====================
    
    def hash_md5(self, text: str) -> str:
        """Calculate MD5 hash (not recommended for security)"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    
    def hash_sha1(self, text: str) -> str:
        """Calculate SHA1 hash (not recommended for security)"""
        return hashlib.sha1(text.encode('utf-8')).hexdigest()
    
    def hash_sha256(self, text: str) -> str:
        """Calculate SHA256 hash"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    
    def hash_sha512(self, text: str) -> str:
        """Calculate SHA512 hash"""
        return hashlib.sha512(text.encode('utf-8')).hexdigest()
    
    def hash_blake2b(self, text: str) -> str:
        """Calculate BLAKE2b hash"""
        return hashlib.blake2b(text.encode('utf-8')).hexdigest()
    
    def hash_file_sha256(self, filepath: str) -> str:
        """Calculate SHA256 hash of a file"""
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    # ==================== ROT13 ====================
    
    def rot13(self, text: str) -> str:
        """Apply ROT13 cipher (self-inverse)"""
        result = []
        for char in text:
            if 'a' <= char <= 'z':
                result.append(chr((ord(char) - ord('a') + 13) % 26 + ord('a')))
            elif 'A' <= char <= 'Z':
                result.append(chr((ord(char) - ord('A') + 13) % 26 + ord('A')))
            else:
                result.append(char)
        return ''.join(result)
    
    # ==================== BINARY ====================
    
    def text_to_binary(self, text: str) -> str:
        """Convert text to binary representation"""
        return ' '.join(format(ord(c), '08b') for c in text)
    
    def binary_to_text(self, binary: str) -> str:
        """Convert binary representation to text"""
        try:
            # Remove spaces and split into 8-bit chunks
            binary = binary.replace(' ', '')
            chunks = [binary[i:i+8] for i in range(0, len(binary), 8)]
            return ''.join(chr(int(chunk, 2)) for chunk in chunks)
        except Exception as e:
            raise ValueError(f"Invalid binary string: {e}")
    
    # ==================== RSA (requires cryptography) ====================
    
    def generate_rsa_keypair(self, key_size: int = 2048) -> RSAKeyPair:
        """
        Generate RSA key pair.
        
        Args:
            key_size: Key size in bits (2048 or 4096 recommended)
            
        Returns:
            RSAKeyPair with PEM encoded keys
        """
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        
        if key_size < 1024:
            raise ValueError("Key size must be at least 1024 bits")
        
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ).decode('utf-8')
        
        public_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        return RSAKeyPair(
            private_key_pem=private_pem,
            public_key_pem=public_pem,
            key_size=key_size
        )
    
    def rsa_encrypt(self, plaintext: str, public_key_pem: str) -> str:
        """
        Encrypt with RSA public key.
        
        Args:
            plaintext: Text to encrypt
            public_key_pem: PEM encoded public key
            
        Returns:
            Base64 encoded ciphertext
        """
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        
        public_key = serialization.load_pem_public_key(
            public_key_pem.encode(),
            backend=default_backend()
        )
        
        # RSA can only encrypt small amounts of data
        max_size = (public_key.key_size // 8) - 66  # OAEP overhead
        if len(plaintext.encode()) > max_size:
            raise ValueError(f"Message too long for RSA. Max: {max_size} bytes")
        
        ciphertext = public_key.encrypt(
            plaintext.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return base64.b64encode(ciphertext).decode('utf-8')
    
    def rsa_decrypt(self, ciphertext_b64: str, private_key_pem: str) -> str:
        """
        Decrypt with RSA private key.
        
        Args:
            ciphertext_b64: Base64 encoded ciphertext
            private_key_pem: PEM encoded private key
            
        Returns:
            Decrypted plaintext
        """
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        
        private_key = serialization.load_pem_private_key(
            private_key_pem.encode(),
            password=None,
            backend=default_backend()
        )
        
        ciphertext = base64.b64decode(ciphertext_b64)
        
        plaintext = private_key.decrypt(
            ciphertext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return plaintext.decode('utf-8')
    
    # ==================== AES (requires cryptography) ====================
    
    def aes_encrypt(self, plaintext: str, key: str) -> Tuple[str, str]:
        """
        Encrypt with AES-256.
        
        Args:
            plaintext: Text to encrypt
            key: Encryption key (will be hashed to 32 bytes)
            
        Returns:
            Tuple of (ciphertext_base64, iv_base64)
        """
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        
        # Derive 32-byte key from password
        key_bytes = hashlib.sha256(key.encode()).digest()
        iv = os.urandom(16)
        
        cipher = Cipher(
            algorithms.AES(key_bytes),
            modes.CFB(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(plaintext.encode()) + encryptor.finalize()
        
        return (
            base64.b64encode(ciphertext).decode('utf-8'),
            base64.b64encode(iv).decode('utf-8')
        )
    
    def aes_decrypt(self, ciphertext_b64: str, key: str, iv_b64: str) -> str:
        """
        Decrypt with AES-256.
        
        Args:
            ciphertext_b64: Base64 encoded ciphertext
            key: Encryption key
            iv_b64: Base64 encoded IV
            
        Returns:
            Decrypted plaintext
        """
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        
        key_bytes = hashlib.sha256(key.encode()).digest()
        iv = base64.b64decode(iv_b64)
        ciphertext = base64.b64decode(ciphertext_b64)
        
        cipher = Cipher(
            algorithms.AES(key_bytes),
            modes.CFB(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext.decode('utf-8')
    
    # ==================== FERNET (requires cryptography) ====================
    
    def fernet_generate_key(self) -> str:
        """Generate a Fernet key"""
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        return Fernet.generate_key().decode('utf-8')
    
    def fernet_encrypt(self, plaintext: str, key: str) -> str:
        """Encrypt with Fernet (symmetric, authenticated)"""
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        f = Fernet(key.encode())
        return f.encrypt(plaintext.encode()).decode('utf-8')
    
    def fernet_decrypt(self, token: str, key: str) -> str:
        """Decrypt with Fernet"""
        if not self._crypto_available:
            raise RuntimeError("cryptography library not installed")
        f = Fernet(key.encode())
        return f.decrypt(token.encode()).decode('utf-8')
    
    # ==================== PASSWORD GENERATION ====================
    
    def generate_password(self, length: int = 16, include_special: bool = True) -> str:
        """Generate a random password"""
        import secrets
        import string
        
        chars = string.ascii_letters + string.digits
        if include_special:
            chars += "!@#$%^&*()_+-="
        
        return ''.join(secrets.choice(chars) for _ in range(length))
