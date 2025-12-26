"""
Test suite for the encrypted chat application
"""

import unittest
import json
import os
from encryption import EncryptionManager
from logging_utils import ChatLogger, MessageLogger
import config


class TestEncryption(unittest.TestCase):
    """Test encryption and decryption"""

    def setUp(self):
        self.manager = EncryptionManager()

    def test_encrypt_decrypt(self):
        """Test basic encryption and decryption"""
        original = "Hello, World!"
        encrypted = self.manager.encrypt(original)
        decrypted = self.manager.decrypt(encrypted)
        self.assertEqual(original, decrypted)

    def test_encrypt_decrypt_bytes(self):
        """Test encryption with bytes input"""
        original_bytes = b"Secret message"
        original_str = original_bytes.decode('utf-8')
        encrypted = self.manager.encrypt(original_bytes)
        decrypted = self.manager.decrypt(encrypted)
        self.assertEqual(original_str, decrypted)

    def test_encrypt_json(self):
        """Test encryption of JSON objects"""
        original_obj = {
            'type': 'chat',
            'username': 'alice',
            'content': 'Hello Bob!',
            'timestamp': '2025-12-26T10:30:00'
        }
        original_json = json.dumps(original_obj)
        encrypted = self.manager.encrypt(original_json)
        decrypted = self.manager.decrypt(encrypted)
        decrypted_obj = json.loads(decrypted)
        self.assertEqual(original_obj, decrypted_obj)

    def test_different_keys_fail(self):
        """Test that different keys cannot decrypt"""
        from encryption import EncryptionManager
        
        manager1 = EncryptionManager()
        manager2 = EncryptionManager(key=b'different_secret_256_bit_key_!!!')
        
        encrypted = manager1.encrypt("Secret")
        
        # Should fail with different key
        with self.assertRaises(ValueError):
            manager2.decrypt(encrypted)

    def test_large_message(self):
        """Test encryption of large messages"""
        large_message = "x" * 10000
        encrypted = self.manager.encrypt(large_message)
        decrypted = self.manager.decrypt(encrypted)
        self.assertEqual(large_message, decrypted)

    def test_special_characters(self):
        """Test encryption with special characters"""
        special_message = "Hello! @#$%^&*() 你好 مرحبا שלום"
        encrypted = self.manager.encrypt(special_message)
        decrypted = self.manager.decrypt(encrypted)
        self.assertEqual(special_message, decrypted)

    def test_key_derivation(self):
        """Test key derivation from password"""
        password = "MySecurePassword123!"
        key1, salt1 = EncryptionManager.generate_key(password)
        key2, salt2 = EncryptionManager.generate_key(password, salt=salt1)
        
        # Same password and salt should produce same key
        self.assertEqual(key1, key2)
        self.assertEqual(len(key1), config.KEY_SIZE)

    def test_invalid_encrypted_data(self):
        """Test decryption fails gracefully with invalid data"""
        with self.assertRaises(ValueError):
            self.manager.decrypt("invalid_base64_data")

    def test_multiple_encryptions_different_ivs(self):
        """Test that multiple encryptions produce different ciphertexts (different IVs)"""
        message = "Same message"
        encrypted1 = self.manager.encrypt(message)
        encrypted2 = self.manager.encrypt(message)
        
        # Should be different due to random IV
        self.assertNotEqual(encrypted1, encrypted2)
        
        # But both should decrypt to the same message
        self.assertEqual(self.manager.decrypt(encrypted1), message)
        self.assertEqual(self.manager.decrypt(encrypted2), message)


class TestLogging(unittest.TestCase):
    """Test logging functionality"""

    def setUp(self):
        self.test_log_file = './logs/test_system.log'
        self.test_msg_file = './logs/test_messages.log'

    def tearDown(self):
        # Cleanup
        for f in [self.test_log_file, self.test_msg_file]:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass

    def test_system_logger(self):
        """Test system logger"""
        logger = ChatLogger(log_file=self.test_log_file, logger_name='TestLogger')
        logger.info("Test info message")
        logger.error("Test error message")
        
        # Check that log file was created
        self.assertTrue(os.path.exists(self.test_log_file))
        
        with open(self.test_log_file, 'r') as f:
            content = f.read()
            self.assertIn("Test info message", content)
            self.assertIn("Test error message", content)

    def test_message_logger(self):
        """Test message logger"""
        msg_logger = MessageLogger(log_file=self.test_msg_file)
        msg_logger.log_message('client_001', 'alice', 'chat', 'Hello Bob!')
        msg_logger.log_message('client_002', 'bob', 'chat', 'Hi Alice!')
        
        # Check that log file was created
        self.assertTrue(os.path.exists(self.test_msg_file))
        
        with open(self.test_msg_file, 'r') as f:
            lines = f.readlines()
            # Header + 2 messages
            self.assertGreaterEqual(len(lines), 3)

    def test_chat_history(self):
        """Test retrieving chat history"""
        msg_logger = MessageLogger(log_file=self.test_msg_file)
        msg_logger.log_message('client_001', 'alice', 'chat', 'Message 1')
        msg_logger.log_message('client_002', 'bob', 'chat', 'Message 2')
        msg_logger.log_message('client_001', 'alice', 'chat', 'Message 3')
        
        history = msg_logger.get_chat_history(limit=10)
        self.assertEqual(len(history), 3)
        self.assertEqual(history[0]['username'], 'alice')
        self.assertEqual(history[2]['content'], 'Message 3')


class TestPadding(unittest.TestCase):
    """Test PKCS7 padding"""

    def setUp(self):
        self.manager = EncryptionManager()

    def test_padding_sizes(self):
        """Test that padding works for various message sizes"""
        test_messages = [
            "a",  # 1 byte
            "ab",  # 2 bytes
            "a" * 15,  # 15 bytes
            "a" * 16,  # 16 bytes (block size)
            "a" * 17,  # 17 bytes
            "a" * 32,  # 32 bytes (2 blocks)
            "a" * 100,  # 100 bytes
        ]
        
        for msg in test_messages:
            encrypted = self.manager.encrypt(msg)
            decrypted = self.manager.decrypt(encrypted)
            self.assertEqual(msg, decrypted, f"Failed for message of size {len(msg)}")


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
