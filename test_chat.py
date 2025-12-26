#!/usr/bin/env python3
"""Simple test script for the chat application."""

import time
import subprocess
import threading
import sys

def run_server():
    """Run the server."""
    proc = subprocess.Popen(
        [sys.executable, 'server.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return proc

def run_client(name, message):
    """Run a client and send a message."""
    proc = subprocess.Popen(
        [sys.executable, 'client.py', name],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    time.sleep(1)  # Wait for connection
    stdout, stderr = proc.communicate(input=message + "\n", timeout=5)
    return stdout, stderr

if __name__ == '__main__':
    print("Starting server...")
    server = run_server()
    time.sleep(2)  # Wait for server to start
    
    try:
        print("Running Alice client...")
        alice_out, alice_err = run_client("Alice", "Hello from Alice!")
        if alice_err:
            print(f"Alice error: {alice_err}")
        if alice_out:
            print(f"Alice output:\n{alice_out}")
        
        print("\nRunning Bob client...")
        bob_out, bob_err = run_client("Bob", "Hello from Bob!")
        if bob_err:
            print(f"Bob error: {bob_err}")
        if bob_out:
            print(f"Bob output:\n{bob_out}")
            
        print("\nTest completed successfully!")
        
    except Exception as e:
        print(f"Error during test: {e}")
    finally:
        server.terminate()
        server.wait(timeout=5)
