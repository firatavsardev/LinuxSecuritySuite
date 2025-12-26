"""
Crypto Tools Page
Encoding, hashing, and encryption utilities.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTextEdit,
    QGroupBox, QComboBox, QTabWidget, QMessageBox,
    QLineEdit, QSplitter
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ui.theme import THEME
from core.crypto_engine import CryptoEngine


class CryptoPage(QWidget):
    """Cryptographic tools page"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine = CryptoEngine()
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup page UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Tab widget
        tabs = QTabWidget()
        
        # Encoding tab
        tabs.addTab(self._create_encoding_tab(), "ENCODING")
        
        # Hashing tab
        tabs.addTab(self._create_hashing_tab(), "HASHING")
        
        # RSA tab
        tabs.addTab(self._create_rsa_tab(), "RSA")
        
        # AES tab
        tabs.addTab(self._create_aes_tab(), "AES")
        
        # Password generator tab
        tabs.addTab(self._create_password_tab(), "PASSWORD GEN")
        
        layout.addWidget(tabs)
    
    def _create_encoding_tab(self) -> QWidget:
        """Create encoding/decoding tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Input section
        input_group = QGroupBox("INPUT")
        input_layout = QVBoxLayout(input_group)
        
        self.enc_input = QTextEdit()
        self.enc_input.setPlaceholderText("Enter text to encode/decode...")
        input_layout.addWidget(self.enc_input)
        
        layout.addWidget(input_group)
        
        # Controls
        controls = QFrame()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        
        self.enc_combo = QComboBox()
        self.enc_combo.addItems([
            "Base64", "Hex", "URL Encode", "ROT13", "Binary"
        ])
        controls_layout.addWidget(QLabel("Method:"))
        controls_layout.addWidget(self.enc_combo)
        
        btn_encode = QPushButton("⬇️ Encode")
        btn_encode.setProperty("class", "primary")
        btn_encode.clicked.connect(self._do_encode)
        
        btn_decode = QPushButton("⬆️ Decode")
        btn_decode.clicked.connect(self._do_decode)
        
        btn_swap = QPushButton("🔄 Swap")
        btn_swap.clicked.connect(self._swap_enc)
        
        controls_layout.addWidget(btn_encode)
        controls_layout.addWidget(btn_decode)
        controls_layout.addWidget(btn_swap)
        controls_layout.addStretch()
        
        layout.addWidget(controls)
        
        # Output section
        output_group = QGroupBox("OUTPUT")
        output_layout = QVBoxLayout(output_group)
        
        self.enc_output = QTextEdit()
        self.enc_output.setReadOnly(True)
        output_layout.addWidget(self.enc_output)
        
        layout.addWidget(output_group)
        
        return widget
    
    def _create_hashing_tab(self) -> QWidget:
        """Create hashing tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Input
        input_group = QGroupBox("INPUT TEXT")
        input_layout = QVBoxLayout(input_group)
        
        self.hash_input = QTextEdit()
        self.hash_input.setPlaceholderText("Enter text to hash...")
        input_layout.addWidget(self.hash_input)
        
        btn_hash = QPushButton("🔐 Calculate Hashes")
        btn_hash.setProperty("class", "primary")
        btn_hash.clicked.connect(self._do_hash)
        input_layout.addWidget(btn_hash)
        
        layout.addWidget(input_group)
        
        # Results
        results_group = QGroupBox("HASH RESULTS")
        results_layout = QGridLayout(results_group)
        results_layout.setSpacing(10)
        
        # Hash labels
        hash_types = ["MD5:", "SHA1:", "SHA256:", "SHA512:", "BLAKE2b:"]
        self.hash_outputs = {}
        
        for i, hash_type in enumerate(hash_types):
            label = QLabel(hash_type)
            label.setStyleSheet(f"color: {THEME['accent']}; font-weight: 600;")
            results_layout.addWidget(label, i, 0)
            
            output = QLineEdit()
            output.setReadOnly(True)
            output.setStyleSheet(f"font-family: '{THEME['font_mono']}';")
            results_layout.addWidget(output, i, 1)
            
            btn_copy = QPushButton("📋")
            btn_copy.setFixedWidth(40)
            btn_copy.clicked.connect(lambda checked, o=output: self._copy_to_clipboard(o.text()))
            results_layout.addWidget(btn_copy, i, 2)
            
            self.hash_outputs[hash_type.replace(":", "")] = output
        
        layout.addWidget(results_group, 1)
        
        return widget
    
    def _create_rsa_tab(self) -> QWidget:
        """Create RSA encryption tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        if not self.engine.advanced_crypto_available:
            label = QLabel("RSA requires the 'cryptography' library.\nInstall with: pip install cryptography")
            label.setStyleSheet(f"color: {THEME['warning']}; font-size: 14px;")
            label.setAlignment(Qt.AlignCenter)
            layout.addWidget(label)
            layout.addStretch()
            return widget
        
        # Key generation
        key_group = QGroupBox("RSA KEY PAIR")
        key_layout = QVBoxLayout(key_group)
        
        btn_gen = QPushButton("🔑 Generate New Key Pair (2048-bit)")
        btn_gen.setProperty("class", "primary")
        btn_gen.clicked.connect(self._generate_rsa)
        key_layout.addWidget(btn_gen)
        
        key_split = QSplitter(Qt.Horizontal)
        
        # Private key
        priv_frame = QFrame()
        priv_layout = QVBoxLayout(priv_frame)
        priv_layout.addWidget(QLabel("Private Key:"))
        self.rsa_private = QTextEdit()
        self.rsa_private.setStyleSheet(f"font-family: '{THEME['font_mono']}'; font-size: 10px;")
        priv_layout.addWidget(self.rsa_private)
        key_split.addWidget(priv_frame)
        
        # Public key
        pub_frame = QFrame()
        pub_layout = QVBoxLayout(pub_frame)
        pub_layout.addWidget(QLabel("Public Key:"))
        self.rsa_public = QTextEdit()
        self.rsa_public.setStyleSheet(f"font-family: '{THEME['font_mono']}'; font-size: 10px;")
        pub_layout.addWidget(self.rsa_public)
        key_split.addWidget(pub_frame)
        
        key_layout.addWidget(key_split)
        layout.addWidget(key_group)
        
        # Encrypt/Decrypt
        crypto_group = QGroupBox("ENCRYPT / DECRYPT")
        crypto_layout = QVBoxLayout(crypto_group)
        
        self.rsa_input = QTextEdit()
        self.rsa_input.setPlaceholderText("Enter text to encrypt/decrypt...")
        self.rsa_input.setMaximumHeight(80)
        crypto_layout.addWidget(self.rsa_input)
        
        btn_layout = QHBoxLayout()
        btn_encrypt = QPushButton("🔒 Encrypt with Public Key")
        btn_encrypt.clicked.connect(self._rsa_encrypt)
        btn_decrypt = QPushButton("🔓 Decrypt with Private Key")
        btn_decrypt.clicked.connect(self._rsa_decrypt)
        btn_layout.addWidget(btn_encrypt)
        btn_layout.addWidget(btn_decrypt)
        crypto_layout.addLayout(btn_layout)
        
        self.rsa_output = QTextEdit()
        self.rsa_output.setReadOnly(True)
        self.rsa_output.setMaximumHeight(80)
        crypto_layout.addWidget(self.rsa_output)
        
        layout.addWidget(crypto_group)
        
        return widget
    
    def _create_aes_tab(self) -> QWidget:
        """Create AES encryption tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        if not self.engine.advanced_crypto_available:
            label = QLabel("AES requires the 'cryptography' library.\nInstall with: pip install cryptography")
            label.setStyleSheet(f"color: {THEME['warning']}; font-size: 14px;")
            label.setAlignment(Qt.AlignCenter)
            layout.addWidget(label)
            layout.addStretch()
            return widget
        
        # Key input
        key_group = QGroupBox("ENCRYPTION KEY")
        key_layout = QHBoxLayout(key_group)
        
        key_layout.addWidget(QLabel("Password/Key:"))
        self.aes_key = QLineEdit()
        self.aes_key.setEchoMode(QLineEdit.Password)
        self.aes_key.setPlaceholderText("Enter encryption password...")
        key_layout.addWidget(self.aes_key)
        
        layout.addWidget(key_group)
        
        # Input
        input_group = QGroupBox("PLAINTEXT / CIPHERTEXT")
        input_layout = QVBoxLayout(input_group)
        
        self.aes_input = QTextEdit()
        self.aes_input.setPlaceholderText("Enter text to encrypt, or ciphertext to decrypt...")
        input_layout.addWidget(self.aes_input)
        
        btn_layout = QHBoxLayout()
        btn_encrypt = QPushButton("🔒 Encrypt")
        btn_encrypt.setProperty("class", "primary")
        btn_encrypt.clicked.connect(self._aes_encrypt)
        btn_decrypt = QPushButton("🔓 Decrypt")
        btn_decrypt.clicked.connect(self._aes_decrypt)
        btn_layout.addWidget(btn_encrypt)
        btn_layout.addWidget(btn_decrypt)
        input_layout.addLayout(btn_layout)
        
        layout.addWidget(input_group)
        
        # IV
        iv_layout = QHBoxLayout()
        iv_layout.addWidget(QLabel("IV (for decryption):"))
        self.aes_iv = QLineEdit()
        self.aes_iv.setPlaceholderText("Base64 encoded IV from encryption")
        iv_layout.addWidget(self.aes_iv)
        layout.addLayout(iv_layout)
        
        # Output
        output_group = QGroupBox("RESULT")
        output_layout = QVBoxLayout(output_group)
        
        self.aes_output = QTextEdit()
        self.aes_output.setReadOnly(True)
        output_layout.addWidget(self.aes_output)
        
        layout.addWidget(output_group)
        
        return widget
    
    def _create_password_tab(self) -> QWidget:
        """Create password generator tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Options
        options_group = QGroupBox("PASSWORD OPTIONS")
        options_layout = QGridLayout(options_group)
        
        options_layout.addWidget(QLabel("Length:"), 0, 0)
        self.pwd_length = QComboBox()
        self.pwd_length.addItems(["8", "12", "16", "20", "24", "32"])
        self.pwd_length.setCurrentIndex(2)  # 16
        options_layout.addWidget(self.pwd_length, 0, 1)
        
        self.pwd_special = QLineEdit()
        self.pwd_special.setText("!@#$%^&*()_+-=")
        options_layout.addWidget(QLabel("Special chars:"), 0, 2)
        options_layout.addWidget(self.pwd_special, 0, 3)
        
        layout.addWidget(options_group)
        
        # Generate button
        btn_gen = QPushButton("🎲 Generate Password")
        btn_gen.setProperty("class", "primary")
        btn_gen.clicked.connect(self._generate_password)
        layout.addWidget(btn_gen)
        
        # Output
        output_group = QGroupBox("GENERATED PASSWORD")
        output_layout = QVBoxLayout(output_group)
        
        self.pwd_output = QLineEdit()
        self.pwd_output.setReadOnly(True)
        self.pwd_output.setStyleSheet(f"""
            font-family: '{THEME['font_mono']}';
            font-size: 20px;
            padding: 15px;
        """)
        output_layout.addWidget(self.pwd_output)
        
        btn_copy = QPushButton("📋 Copy to Clipboard")
        btn_copy.clicked.connect(lambda: self._copy_to_clipboard(self.pwd_output.text()))
        output_layout.addWidget(btn_copy)
        
        layout.addWidget(output_group)
        layout.addStretch()
        
        return widget
    
    # ==================== Encoding Methods ====================
    
    def _do_encode(self):
        """Perform encoding"""
        text = self.enc_input.toPlainText()
        method = self.enc_combo.currentText()
        
        try:
            if method == "Base64":
                result = self.engine.base64_encode(text)
            elif method == "Hex":
                result = self.engine.hex_encode(text)
            elif method == "URL Encode":
                result = self.engine.url_encode(text)
            elif method == "ROT13":
                result = self.engine.rot13(text)
            elif method == "Binary":
                result = self.engine.text_to_binary(text)
            else:
                result = text
            
            self.enc_output.setText(result)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
    
    def _do_decode(self):
        """Perform decoding"""
        text = self.enc_input.toPlainText()
        method = self.enc_combo.currentText()
        
        try:
            if method == "Base64":
                result = self.engine.base64_decode(text)
            elif method == "Hex":
                result = self.engine.hex_decode(text)
            elif method == "URL Encode":
                result = self.engine.url_decode(text)
            elif method == "ROT13":
                result = self.engine.rot13(text)
            elif method == "Binary":
                result = self.engine.binary_to_text(text)
            else:
                result = text
            
            self.enc_output.setText(result)
            
        except Exception as e:
            QMessageBox.warning(self, "Decode Error", str(e))
    
    def _swap_enc(self):
        """Swap input and output"""
        input_text = self.enc_input.toPlainText()
        output_text = self.enc_output.toPlainText()
        self.enc_input.setText(output_text)
        self.enc_output.setText(input_text)
    
    # ==================== Hashing Methods ====================
    
    def _do_hash(self):
        """Calculate all hashes"""
        text = self.hash_input.toPlainText()
        
        self.hash_outputs["MD5"].setText(self.engine.hash_md5(text))
        self.hash_outputs["SHA1"].setText(self.engine.hash_sha1(text))
        self.hash_outputs["SHA256"].setText(self.engine.hash_sha256(text))
        self.hash_outputs["SHA512"].setText(self.engine.hash_sha512(text))
        self.hash_outputs["BLAKE2b"].setText(self.engine.hash_blake2b(text))
    
    # ==================== RSA Methods ====================
    
    def _generate_rsa(self):
        """Generate RSA key pair"""
        try:
            keypair = self.engine.generate_rsa_keypair(2048)
            self.rsa_private.setText(keypair.private_key_pem)
            self.rsa_public.setText(keypair.public_key_pem)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))
    
    def _rsa_encrypt(self):
        """Encrypt with RSA"""
        try:
            text = self.rsa_input.toPlainText()
            public_key = self.rsa_public.toPlainText()
            
            if not public_key:
                QMessageBox.warning(self, "Error", "Please generate or enter a public key")
                return
            
            result = self.engine.rsa_encrypt(text, public_key)
            self.rsa_output.setText(result)
            
        except Exception as e:
            QMessageBox.warning(self, "Encrypt Error", str(e))
    
    def _rsa_decrypt(self):
        """Decrypt with RSA"""
        try:
            ciphertext = self.rsa_input.toPlainText()
            private_key = self.rsa_private.toPlainText()
            
            if not private_key:
                QMessageBox.warning(self, "Error", "Please generate or enter a private key")
                return
            
            result = self.engine.rsa_decrypt(ciphertext, private_key)
            self.rsa_output.setText(result)
            
        except Exception as e:
            QMessageBox.warning(self, "Decrypt Error", str(e))
    
    # ==================== AES Methods ====================
    
    def _aes_encrypt(self):
        """Encrypt with AES"""
        try:
            text = self.aes_input.toPlainText()
            key = self.aes_key.text()
            
            if not key:
                QMessageBox.warning(self, "Error", "Please enter an encryption key")
                return
            
            ciphertext, iv = self.engine.aes_encrypt(text, key)
            self.aes_output.setText(f"Ciphertext: {ciphertext}")
            self.aes_iv.setText(iv)
            
        except Exception as e:
            QMessageBox.warning(self, "Encrypt Error", str(e))
    
    def _aes_decrypt(self):
        """Decrypt with AES"""
        try:
            ciphertext = self.aes_input.toPlainText()
            key = self.aes_key.text()
            iv = self.aes_iv.text()
            
            if not key or not iv:
                QMessageBox.warning(self, "Error", "Please enter key and IV")
                return
            
            result = self.engine.aes_decrypt(ciphertext, key, iv)
            self.aes_output.setText(result)
            
        except Exception as e:
            QMessageBox.warning(self, "Decrypt Error", str(e))
    
    # ==================== Password Methods ====================
    
    def _generate_password(self):
        """Generate random password"""
        length = int(self.pwd_length.currentText())
        include_special = bool(self.pwd_special.text())
        
        password = self.engine.generate_password(length, include_special)
        self.pwd_output.setText(password)
    
    # ==================== Utility Methods ====================
    
    def _copy_to_clipboard(self, text: str):
        """Copy text to clipboard"""
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(text)
