"""Encrypted chat client with interactive message handling."""

import socket
import threading
import struct
import sys
import logging
from config.config import (
    SERVER_HOST, SERVER_PORT, ENCRYPTION_KEY, BUFFER_SIZE, HEADER_SIZE
)
from encryption import EncryptionManager
from logger import chat_logger


class ChatClient:
    """Chat client with encryption support."""

    def __init__(self, username: str, host: str = SERVER_HOST, port: int = SERVER_PORT):
        """
        Initialize chat client.
        
        Args:
            username: Client username
            host: Server host
            port: Server port
        """
        self.username = username
        self.host = host
        self.port = port
        self.socket = None
        self.encryption = EncryptionManager(ENCRYPTION_KEY)
        self.connected = False

        chat_logger.log_client_event(
            f"Initializing client: {username}"
        )

    def connect(self):
        """Connect to the chat server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))

            # Send username
            self.socket.sendall(self.username.encode('utf-8'))

            self.connected = True
            chat_logger.log_client_event(
                f"Client {self.username} connected to {self.host}:{self.port}"
            )

            # Start receiving messages in background thread
            receive_thread = threading.Thread(
                target=self._receive_messages,
                daemon=True
            )
            receive_thread.start()

            return True

        except Exception as e:
            chat_logger.log_client_event(
                f"Connection failed: {e}",
                level=logging.ERROR
            )
            return False

    def send_message(self, message: str):
        """
        Send encrypted message to server.
        
        Args:
            message: Message to send
        """
        if not self.connected or not self.socket:
            print("Not connected to server")
            return

        try:
            # Encrypt message
            encrypted_message = self.encryption.encrypt(message)

            # Create length header
            length_header = struct.pack('!I', len(encrypted_message))

            # Send header + encrypted message
            self.socket.sendall(length_header + encrypted_message)

            chat_logger.log_message(self.username, "SERVER", "SENT")

        except Exception as e:
            chat_logger.log_client_event(
                f"Error sending message: {e}",
                level=logging.ERROR
            )
            self.connected = False

    def _receive_exact(self, size: int) -> bytes:
        """
        Receive exactly 'size' bytes from socket.
        
        Args:
            size: Number of bytes to receive
            
        Returns:
            bytes: Received data
            
        Raises:
            ConnectionError: If connection is lost before receiving all data
        """
        data = b''
        while len(data) < size:
            chunk = self.socket.recv(size - len(data))
            if not chunk:
                raise ConnectionError("Server closed connection")
            data += chunk
        return data

    def _receive_messages(self):
        """Receive and decrypt messages from server."""
        try:
            while self.connected:
                # Receive message length header (exactly HEADER_SIZE bytes)
                length_header = self._receive_exact(HEADER_SIZE)

                message_length = struct.unpack('!I', length_header)[0]

                # Receive encrypted message
                encrypted_message = self._receive_exact(message_length)

                # Decrypt message
                try:
                    decrypted_message = self.encryption.decrypt(encrypted_message)
                    print(f"\n{decrypted_message}")
                    print(f"{self.username}> ", end='', flush=True)

                    chat_logger.log_message(self.username, "SELF", "RECEIVED")

                except Exception as e:
                    chat_logger.log_client_event(
                        f"Decryption error: {e}",
                        level=logging.ERROR
                    )

        except ConnectionError:
            print("\nServer closed connection")
        except Exception as e:
            chat_logger.log_client_event(
                f"Receive error: {e}",
                level=logging.ERROR
            )
        finally:
            self.connected = False

    def interactive_chat(self):
        """Start interactive chat session."""
        print(f"Connected as {self.username}. Type messages or 'quit' to exit.\n")

        while self.connected:
            try:
                message = input(f"{self.username}> ").strip()

                if message.lower() == 'quit':
                    print("Disconnecting...")
                    break

                if message:
                    self.send_message(message)

            except KeyboardInterrupt:
                print("\nDisconnecting...")
                break
            except Exception as e:
                print(f"Error: {e}")
                break

        self.disconnect()

    def disconnect(self):
        """Disconnect from server."""
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        chat_logger.log_client_event(f"Client {self.username} disconnected")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python client.py <username>")
        print("Example: python client.py Alice")
        sys.exit(1)

    username = sys.argv[1]
    client = ChatClient(username)

    if client.connect():
        client.interactive_chat()
    else:
        print("Failed to connect to server")
