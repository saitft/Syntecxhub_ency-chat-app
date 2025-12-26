"""Encryption module using AES-256-CBC with secure IV handling."""

import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


class EncryptionManager:
    """Manages encryption and decryption of messages using AES-256-CBC."""

    def __init__(self, key: bytes):
        """
        Initialize encryption manager with a shared key.
        
        Args:
            key: 32-byte key for AES-256 encryption
        """
        if len(key) != 32:
            raise ValueError("Key must be 32 bytes for AES-256")
        self.key = key

    def encrypt(self, plaintext: str) -> bytes:
        """
        Encrypt plaintext message.
        
        Args:
            plaintext: Message to encrypt
            
        Returns:
            bytes: IV (16 bytes) + Ciphertext
        """
        # Generate a random IV for each message (secure, unpredictable)
        iv = os.urandom(16)
        
        # Create cipher object in CBC mode
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        
        # Pad plaintext to multiple of 16 bytes
        padded_plaintext = pad(plaintext.encode('utf-8'), AES.block_size)
        
        # Encrypt
        ciphertext = cipher.encrypt(padded_plaintext)
        
        # Return IV + ciphertext (IV is not secret, but should be unpredictable)
        return iv + ciphertext

    def decrypt(self, encrypted_data: bytes) -> str:
        """
        Decrypt encrypted message.
        
        Args:
            encrypted_data: bytes containing IV (16 bytes) + Ciphertext
            
        Returns:
            str: Decrypted plaintext message
        """
        # Extract IV from first 16 bytes
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        
        # Create cipher object with the extracted IV
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        
        # Decrypt
        padded_plaintext = cipher.decrypt(ciphertext)
        
        # Unpad to get original plaintext
        plaintext = unpad(padded_plaintext, AES.block_size)
        
        return plaintext.decode('utf-8')
