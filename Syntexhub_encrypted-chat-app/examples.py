"""
Advanced Usage Examples
Demonstrates how to use the encrypted chat components programmatically
"""

from encryption import EncryptionManager
from server import ChatServer
from client import ChatClient
from logging_utils import ChatLogger, MessageLogger
import json


def example_1_basic_encryption():
    """Example 1: Basic encryption and decryption"""
    print("\n" + "="*60)
    print("Example 1: Basic Encryption and Decryption")
    print("="*60)
    
    manager = EncryptionManager()
    
    # Encrypt a message
    original_message = "Hello, this is a secret message!"
    encrypted = manager.encrypt(original_message)
    
    print(f"Original:  {original_message}")
    print(f"Encrypted: {encrypted[:50]}...")  # Show first 50 chars
    
    # Decrypt the message
    decrypted = manager.decrypt(encrypted)
    print(f"Decrypted: {decrypted}")
    print(f"Match: {original_message == decrypted}")


def example_2_key_derivation():
    """Example 2: Deriving keys from passwords"""
    print("\n" + "="*60)
    print("Example 2: Key Derivation from Password")
    print("="*60)
    
    password = "MySuperSecurePassword123!"
    
    # Derive key from password
    key, salt = EncryptionManager.generate_key(password)
    
    print(f"Password: {password}")
    print(f"Derived Key Length: {len(key)} bytes")
    print(f"Salt Length: {len(salt)} bytes")
    
    # Create manager with derived key
    manager = EncryptionManager(key=key)
    
    # Test encryption with derived key
    test_message = "Message encrypted with password-derived key"
    encrypted = manager.encrypt(test_message)
    decrypted = manager.decrypt(encrypted)
    
    print(f"\nTest Message: {test_message}")
    print(f"Encryption/Decryption Success: {test_message == decrypted}")
    
    # Show that same password with same salt produces same key
    key2, _ = EncryptionManager.generate_key(password, salt=salt)
    print(f"Key Consistency: {key == key2}")


def example_3_json_encryption():
    """Example 3: Encrypting JSON messages"""
    print("\n" + "="*60)
    print("Example 3: JSON Message Encryption")
    print("="*60)
    
    manager = EncryptionManager()
    
    # Create a complex message object
    message_obj = {
        'type': 'chat',
        'username': 'alice',
        'content': 'Hello Bob, this is a secret message!',
        'timestamp': '2025-12-26T10:30:45.123456',
        'metadata': {
            'device': 'laptop',
            'location': 'office'
        }
    }
    
    # Encrypt the JSON
    json_string = json.dumps(message_obj)
    encrypted = manager.encrypt(json_string)
    
    print(f"Original JSON:")
    print(json.dumps(message_obj, indent=2))
    
    # Decrypt and parse
    decrypted_json = manager.decrypt(encrypted)
    decrypted_obj = json.loads(decrypted_json)
    
    print(f"\nDecrypted successfully: {message_obj == decrypted_obj}")


def example_4_multiple_encryptions():
    """Example 4: Showing that multiple encryptions produce different outputs"""
    print("\n" + "="*60)
    print("Example 4: Random IVs - Multiple Encryptions")
    print("="*60)
    
    manager = EncryptionManager()
    message = "Same message, different encryptions"
    
    # Encrypt the same message multiple times
    encrypted_1 = manager.encrypt(message)
    encrypted_2 = manager.encrypt(message)
    encrypted_3 = manager.encrypt(message)
    
    print(f"Message: {message}")
    print(f"\nEncrypted 1: {encrypted_1[:40]}...")
    print(f"Encrypted 2: {encrypted_2[:40]}...")
    print(f"Encrypted 3: {encrypted_3[:40]}...")
    
    print(f"\nAll different (due to random IVs): {encrypted_1 != encrypted_2 and encrypted_2 != encrypted_3}")
    
    # But all decrypt to the same message
    print(f"\nDecrypt 1: {manager.decrypt(encrypted_1)}")
    print(f"Decrypt 2: {manager.decrypt(encrypted_2)}")
    print(f"Decrypt 3: {manager.decrypt(encrypted_3)}")


def example_5_logging():
    """Example 5: Using the logging system"""
    print("\n" + "="*60)
    print("Example 5: System and Message Logging")
    print("="*60)
    
    # Create loggers
    system_logger = ChatLogger(log_file='./logs/example_system.log', logger_name='Example')
    msg_logger = MessageLogger(log_file='./logs/example_messages.log')
    
    # Log some system events
    system_logger.info("Example application started")
    system_logger.debug("Initializing message logging")
    
    # Log some messages
    msg_logger.log_message('client_001', 'alice', 'chat', 'Hello everyone!')
    msg_logger.log_message('client_002', 'bob', 'chat', 'Hi Alice!')
    msg_logger.log_message('client_001', 'alice', 'chat', 'How are you?')
    
    # Log system events
    msg_logger.log_system_event('user_joined', 'alice joined from 192.168.1.100')
    msg_logger.log_system_event('user_joined', 'bob joined from 192.168.1.101')
    
    print("Messages logged successfully")
    
    # Retrieve chat history
    history = msg_logger.get_chat_history(limit=10)
    print(f"\nChat history ({len(history)} messages):")
    for msg in history:
        print(f"  [{msg['timestamp']}] {msg['username']}: {msg['content'][:50]}")


def example_6_message_sizes():
    """Example 6: Testing with various message sizes"""
    print("\n" + "="*60)
    print("Example 6: Various Message Sizes")
    print("="*60)
    
    manager = EncryptionManager()
    
    test_sizes = [1, 10, 16, 100, 1000, 10000]
    
    for size in test_sizes:
        message = "x" * size
        encrypted = manager.encrypt(message)
        decrypted = manager.decrypt(encrypted)
        
        success = message == decrypted
        print(f"Size: {size:6} bytes | Encrypted: {len(encrypted):6} chars | Success: {success}")


def example_7_special_characters():
    """Example 7: Unicode and special characters"""
    print("\n" + "="*60)
    print("Example 7: Unicode and Special Characters")
    print("="*60)
    
    manager = EncryptionManager()
    
    test_messages = [
        "Hello, World! @#$%^&*()",
        "你好世界 (Chinese)",
        "مرحبا بالعالم (Arabic)",
        "שלום עולם (Hebrew)",
        "Здравствуй, мир! (Russian)",
        "مرحبا بالعالم 你好 שלום 🚀🎉",  # Mixed with emojis
    ]
    
    for msg in test_messages:
        encrypted = manager.encrypt(msg)
        decrypted = manager.decrypt(encrypted)
        success = msg == decrypted
        print(f"✓ {msg[:30]:30} | Success: {success}")


def example_8_custom_key():
    """Example 8: Using a custom key"""
    print("\n" + "="*60)
    print("Example 8: Custom Encryption Keys")
    print("="*60)
    
    # Create two managers with different keys
    key1 = b'This_is_a_256bit_secret_key!!!1'  # 32 bytes
    key2 = b'This_is_a_256bit_secret_key!!!2'  # 32 bytes
    
    manager1 = EncryptionManager(key=key1)
    manager2 = EncryptionManager(key=key2)
    
    message = "Secret message"
    
    # Encrypt with key1
    encrypted = manager1.encrypt(message)
    
    # Try to decrypt with key1 (should work)
    try:
        decrypted1 = manager1.decrypt(encrypted)
        print(f"✓ Decrypted with correct key: {decrypted1}")
    except Exception as e:
        print(f"✗ Failed with correct key: {e}")
    
    # Try to decrypt with key2 (should fail)
    try:
        decrypted2 = manager2.decrypt(encrypted)
        print(f"✗ Decrypted with wrong key (this shouldn't happen!): {decrypted2}")
    except ValueError as e:
        print(f"✓ Correctly rejected by wrong key: {e}")


def run_all_examples():
    """Run all examples"""
    print("\n")
    print("#" * 60)
    print("# ENCRYPTED CHAT APPLICATION - USAGE EXAMPLES")
    print("#" * 60)
    
    try:
        example_1_basic_encryption()
        example_2_key_derivation()
        example_3_json_encryption()
        example_4_multiple_encryptions()
        example_5_logging()
        example_6_message_sizes()
        example_7_special_characters()
        example_8_custom_key()
        
        print("\n")
        print("#" * 60)
        print("# ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("#" * 60)
        print("\n")
        
    except Exception as e:
        print(f"\nError running examples: {e}")


if __name__ == '__main__':
    run_all_examples()
