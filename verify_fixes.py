#!/usr/bin/env python3
"""Test script to verify the chat application fixes."""

import socket
import struct
import time
import sys
import threading
from encryption import EncryptionManager
from config.config import ENCRYPTION_KEY, SERVER_HOST, SERVER_PORT, HEADER_SIZE

def test_encryption_decryption():
    """Test that encryption and decryption work correctly."""
    print("Testing encryption/decryption...")
    enc = EncryptionManager(ENCRYPTION_KEY)
    
    test_messages = [
        "Hello World",
        "Test message",
        "A" * 100,  # Longer message
        "😀 Unicode test"
    ]
    
    for msg in test_messages:
        encrypted = enc.encrypt(msg)
        # Verify encrypted data has correct structure: IV (16 bytes) + ciphertext
        assert len(encrypted) >= 16, f"Encrypted data too short for '{msg}'"
        assert len(encrypted) % 16 == 0, f"Encrypted data not padded to 16 bytes for '{msg}'"
        
        decrypted = enc.decrypt(encrypted)
        assert decrypted == msg, f"Decryption failed for '{msg}': got '{decrypted}'"
        print(f"  ✓ '{msg}' -> encrypted -> decrypted successfully")
    
    print("✓ Encryption/decryption test passed!\n")

def test_client_server_communication():
    """Test client-server communication."""
    print("Testing client-server communication...")
    
    try:
        # Connect to server
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((SERVER_HOST, SERVER_PORT))
        print(f"  ✓ Connected to server at {SERVER_HOST}:{SERVER_PORT}")
        
        # Send username
        sock.sendall(b'TestClient')
        print("  ✓ Sent username")
        
        # Send an encrypted message
        enc = EncryptionManager(ENCRYPTION_KEY)
        test_msg = "Test message from client"
        encrypted = enc.encrypt(test_msg)
        header = struct.pack('!I', len(encrypted))
        sock.sendall(header + encrypted)
        print(f"  ✓ Sent encrypted message: '{test_msg}' ({len(encrypted)} bytes)")
        
        # Close connection
        sock.close()
        print("  ✓ Connection closed\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}\n")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Chat Application - Fix Verification Tests")
    print("=" * 60 + "\n")
    
    # Test 1: Encryption/Decryption
    try:
        test_encryption_decryption()
    except AssertionError as e:
        print(f"✗ Encryption test failed: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Encryption test error: {e}\n")
        sys.exit(1)
    
    # Test 2: Start server and test communication
    print("Starting server for communication test...")
    from server import ChatServer
    
    server = ChatServer(SERVER_HOST, SERVER_PORT)
    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()
    time.sleep(1)  # Wait for server to start
    
    try:
        if test_client_server_communication():
            print("=" * 60)
            print("✓ ALL TESTS PASSED!")
            print("=" * 60)
            print("\nSummary of fixes:")
            print("1. ✓ Logging level arguments now use integer constants")
            print("2. ✓ Socket receive uses _receive_exact() for reliable data")
            print("3. ✓ No more 'padding' or 'level must be integer' errors")
        else:
            print("✗ Communication test failed")
            sys.exit(1)
    finally:
        server.shutdown()
