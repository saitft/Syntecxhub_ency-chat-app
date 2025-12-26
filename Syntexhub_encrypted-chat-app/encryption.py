"""
Encryption utilities using AES-256 with CBC mode
Handles symmetric encryption/decryption with secure IV usage
"""

import os
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import config


class EncryptionManager:
    """
    Handles AES-256-CBC encryption and decryption with proper IV management
    """

    def __init__(self, key=None):
        """
        Initialize encryption manager with a key
        
        Args:
            key: Encryption key (32 bytes for AES-256). If None, uses pre-shared key.
        """
        if key is None:
            self.key = config.PRE_SHARED_KEY
        else:
            if len(key) != config.KEY_SIZE:
                raise ValueError(f"Key must be {config.KEY_SIZE} bytes for AES-256")
            self.key = key

        self.backend = default_backend()

    def encrypt(self, plaintext):
        """
        Encrypt plaintext using AES-256-CBC
        
        Args:
            plaintext: String or bytes to encrypt
            
        Returns:
            Base64 encoded string containing: IV + ciphertext
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')

        # Generate random IV for each encryption (critical for security)
        iv = os.urandom(config.IV_SIZE)

        # Create cipher
        cipher = Cipher(
            algorithms.AES(self.key),
            modes.CBC(iv),
            backend=self.backend
        )
        encryptor = cipher.encryptor()

        # Encrypt with PKCS7 padding (automatic with cryptography library)
        # For manual padding, we use a simple approach
        padded_plaintext = self._pad(plaintext)
        ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()

        # Combine IV and ciphertext, then base64 encode
        encrypted_data = iv + ciphertext
        encoded = base64.b64encode(encrypted_data).decode('utf-8')

        return encoded

    def decrypt(self, encoded_ciphertext):
        """
        Decrypt ciphertext encrypted with the encrypt method
        
        Args:
            encoded_ciphertext: Base64 encoded string (IV + ciphertext)
            
        Returns:
            Decrypted string
        """
        try:
            # Decode from base64
            encrypted_data = base64.b64decode(encoded_ciphertext.encode('utf-8'))

            # Extract IV (first 16 bytes) and ciphertext
            iv = encrypted_data[:config.IV_SIZE]
            ciphertext = encrypted_data[config.IV_SIZE:]

            # Create cipher with extracted IV
            cipher = Cipher(
                algorithms.AES(self.key),
                modes.CBC(iv),
                backend=self.backend
            )
            decryptor = cipher.decryptor()

            # Decrypt
            padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

            # Remove padding
            plaintext = self._unpad(padded_plaintext)

            return plaintext.decode('utf-8')

        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")

    @staticmethod
    def _pad(data):
        """
        Apply PKCS7 padding to data
        
        Args:
            data: Bytes to pad
            
        Returns:
            Padded bytes
        """
        padding_length = config.BLOCK_SIZE - (len(data) % config.BLOCK_SIZE)
        padding = bytes([padding_length] * padding_length)
        return data + padding

    @staticmethod
    def _unpad(data):
        """
        Remove PKCS7 padding from data
        
        Args:
            data: Padded bytes
            
        Returns:
            Unpadded bytes
        """
        padding_length = data[-1]
        if padding_length > config.BLOCK_SIZE or padding_length == 0:
            raise ValueError("Invalid padding")
        return data[:-padding_length]

    @staticmethod
    def generate_key(password, salt=None):
        """
        Derive a key from a password using PBKDF2
        
        Args:
            password: String password
            salt: Salt bytes (generated if not provided)
            
        Returns:
            Tuple of (key, salt) both as bytes
        """
        if isinstance(password, str):
            password = password.encode('utf-8')

        if salt is None:
            salt = os.urandom(16)

        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=config.KEY_SIZE,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = kdf.derive(password)
        return key, salt

    def test_encryption(self):
        """
        Test encryption and decryption
        
        Returns:
            True if successful
        """
        test_message = "Test message for encryption"
        encrypted = self.encrypt(test_message)
        decrypted = self.decrypt(encrypted)
        return decrypted == test_message


if __name__ == '__main__':
    # Test the encryption manager
    manager = EncryptionManager()
    
    test_msg = "Hello, this is a secret message!"
    print(f"Original: {test_msg}")
    
    encrypted = manager.encrypt(test_msg)
    print(f"Encrypted: {encrypted}")
    
    decrypted = manager.decrypt(encrypted)
    print(f"Decrypted: {decrypted}")
    
    print(f"\nTest passed: {test_msg == decrypted}")
    
    # Test key derivation
    key, salt = EncryptionManager.generate_key("my_password")
    print(f"\nDerived key length: {len(key)} bytes")
    print(f"Salt length: {len(salt)} bytes")
