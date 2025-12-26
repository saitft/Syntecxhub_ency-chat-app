"""Encrypted chat server supporting multiple concurrent clients."""

import socket
import threading
import struct
import time
import logging
from config.config import (
    SERVER_HOST, SERVER_PORT, ENCRYPTION_KEY, BUFFER_SIZE,
    HEADER_SIZE, MAX_CLIENTS, SOCKET_TIMEOUT
)
from encryption import EncryptionManager
from logger import chat_logger


class ChatServer:
    """Multi-threaded chat server with encryption support."""

    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT):
        """
        Initialize chat server.
        
        Args:
            host: Server host address
            port: Server port
        """
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}  # {client_id: (socket, address, username)}
        self.client_lock = threading.Lock()
        self.next_client_id = 1
        self.encryption = EncryptionManager(ENCRYPTION_KEY)

        chat_logger.log_server_event(
            f"Initializing server at {host}:{port}"
        )

    def start(self):
        """Start the chat server."""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(MAX_CLIENTS)

            chat_logger.log_server_event(
                f"Server started. Listening on {self.host}:{self.port}"
            )

            # Accept client connections
            while True:
                try:
                    client_socket, address = self.server_socket.accept()
                    client_id = self.next_client_id
                    self.next_client_id += 1

                    chat_logger.log_client_event(
                        f"Connection attempt from {address} (Client ID: {client_id})"
                    )

                    # Handle client in separate thread
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_id, client_socket, address),
                        daemon=True
                    )
                    client_thread.start()

                except socket.timeout:
                    continue
                except Exception as e:
                    chat_logger.log_server_event(
                        f"Error accepting connection: {e}",
                        level=logging.ERROR
                    )

        except Exception as e:
            chat_logger.log_server_event(
                f"Server error: {e}",
                level=logging.ERROR
            )
        finally:
            self.shutdown()

    def _receive_exact(self, sock: socket.socket, size: int) -> bytes:
        """
        Receive exactly 'size' bytes from socket.
        
        Args:
            sock: Socket object
            size: Number of bytes to receive
            
        Returns:
            bytes: Received data
            
        Raises:
            ConnectionError: If connection is lost before receiving all data
        """
        data = b''
        while len(data) < size:
            chunk = sock.recv(size - len(data))
            if not chunk:
                raise ConnectionError("Connection lost")
            data += chunk
        return data

    def _handle_client(self, client_id: int, client_socket: socket.socket,
                       address: tuple):
        """
        Handle individual client connection.
        
        Args:
            client_id: Unique client identifier
            client_socket: Client socket object
            address: Client address tuple
        """
        client_socket.settimeout(SOCKET_TIMEOUT)
        username = None

        try:
            # Receive username (unencrypted for initial setup)
            username_data = client_socket.recv(256)
            if not username_data:
                return

            username = username_data.decode('utf-8').strip()

            with self.client_lock:
                self.clients[client_id] = (client_socket, address, username)

            chat_logger.log_client_event(
                f"Client {client_id} ({username}) connected from {address}"
            )

            # Broadcast join message
            self._broadcast_message(
                f"[SERVER] {username} joined the chat",
                exclude_client_id=None,
                is_encrypted=False
            )

            # Handle incoming messages
            while True:
                # Receive message length (4 bytes)
                length_header = self._receive_exact(client_socket, HEADER_SIZE)

                message_length = struct.unpack('!I', length_header)[0]

                # Receive encrypted message
                encrypted_message = self._receive_exact(client_socket, message_length)

                # Decrypt message
                try:
                    decrypted_message = self.encryption.decrypt(encrypted_message)
                    chat_logger.log_message(username, "ALL", "MESSAGE")

                    # Broadcast decrypted message
                    self._broadcast_message(
                        f"[{username}] {decrypted_message}",
                        exclude_client_id=client_id,
                        is_encrypted=True
                    )
                except Exception as e:
                    chat_logger.log_server_event(
                        f"Decryption error from {username}: {e}",
                        level=logging.ERROR
                    )

        except socket.timeout:
            chat_logger.log_client_event(
                f"Client {client_id} ({username}) timeout",
                level=logging.WARNING
            )
        except Exception as e:
            chat_logger.log_server_event(
                f"Error handling client {client_id} ({username}): {e}",
                level=logging.ERROR
            )
        finally:
            # Remove client and notify others
            with self.client_lock:
                if client_id in self.clients:
                    del self.clients[client_id]

            if username:
                chat_logger.log_client_event(
                    f"Client {client_id} ({username}) disconnected"
                )
                self._broadcast_message(
                    f"[SERVER] {username} left the chat",
                    exclude_client_id=None,
                    is_encrypted=False
                )

            try:
                client_socket.close()
            except:
                pass

    def _broadcast_message(self, message: str, exclude_client_id: int = None,
                           is_encrypted: bool = True):
        """
        Broadcast message to all connected clients.
        
        Args:
            message: Message to broadcast
            exclude_client_id: Client ID to exclude (sender)
            is_encrypted: Whether to encrypt the message
        """
        if is_encrypted:
            encrypted_msg = self.encryption.encrypt(message)
            msg_bytes = encrypted_msg
        else:
            msg_bytes = message.encode('utf-8')

        # Prepare length header
        length_header = struct.pack('!I', len(msg_bytes))

        with self.client_lock:
            for client_id, (client_socket, _, _) in self.clients.items():
                if exclude_client_id is not None and client_id == exclude_client_id:
                    continue

                try:
                    client_socket.sendall(length_header + msg_bytes)
                except Exception as e:
                    chat_logger.log_server_event(
                        f"Error broadcasting to client {client_id}: {e}",
                        level=logging.ERROR
                    )

    def shutdown(self):
        """Shutdown the server gracefully."""
        chat_logger.log_server_event("Server shutting down...")

        with self.client_lock:
            for client_id, (client_socket, _, username) in self.clients.items():
                try:
                    client_socket.close()
                except:
                    pass
                chat_logger.log_client_event(f"Client {client_id} ({username}) closed")

        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass

        chat_logger.log_server_event("Server stopped")


if __name__ == '__main__':
    server = ChatServer()
    try:
        server.start()
    except KeyboardInterrupt:
        chat_logger.log_server_event("Server interrupted by user")
        server.shutdown()
