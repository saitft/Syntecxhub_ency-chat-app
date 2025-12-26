"""
Encrypted Chat Server
Handles multiple client connections with encrypted communication
"""

import socket
import threading
import json
from datetime import datetime
import config
from encryption import EncryptionManager
from logging_utils import ChatLogger, MessageLogger


class ChatServer:
    """
    Multi-threaded chat server with encryption support
    """

    def __init__(self, host=None, port=None):
        """
        Initialize chat server
        
        Args:
            host: Server host (default from config)
            port: Server port (default from config)
        """
        self.host = host or config.SERVER_HOST
        self.port = port or config.SERVER_PORT
        self.server_socket = None
        self.clients = {}  # {client_id: {'socket': socket, 'username': username}}
        self.clients_lock = threading.Lock()
        self.encryption_manager = EncryptionManager()
        self.logger = ChatLogger(log_file=config.SERVER_LOG_FILE, logger_name='ChatServer')
        self.message_logger = MessageLogger(log_file=config.MESSAGE_LOG_FILE)
        self.running = False
        self.client_counter = 0

    def start(self):
        """Start the server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(config.MAX_CONNECTIONS)
            self.running = True

            self.logger.info(f"Server started on {self.host}:{self.port}")
            self.message_logger.log_system_event("server_started", 
                                                 f"Server listening on {self.host}:{self.port}")

            # Start accepting connections
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    self.client_counter += 1
                    client_id = f"client_{self.client_counter:04d}"

                    self.logger.info(f"New connection from {client_address} (ID: {client_id})")

                    # Start client handler thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address, client_id),
                        daemon=True
                    )
                    client_thread.start()

                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self.logger.error(f"Error accepting connection: {e}")

        except Exception as e:
            self.logger.error(f"Server error: {e}")
        finally:
            self.stop()

    def handle_client(self, client_socket, client_address, client_id):
        """
        Handle individual client connection
        
        Args:
            client_socket: Client socket object
            client_address: Client address tuple
            client_id: Unique client identifier
        """
        username = None
        try:
            client_socket.settimeout(config.SOCKET_TIMEOUT)

            # First message should be username
            initial_data = client_socket.recv(config.BUFFER_SIZE)
            if not initial_data:
                return

            try:
                initial_message = self.encryption_manager.decrypt(initial_data.decode('utf-8'))
                message_obj = json.loads(initial_message)
                username = message_obj.get('username', 'Unknown')
            except Exception as e:
                self.logger.error(f"Error processing initial message from {client_id}: {e}")
                return

            with self.clients_lock:
                self.clients[client_id] = {
                    'socket': client_socket,
                    'username': username,
                    'address': client_address
                }

            self.logger.info(f"User '{username}' connected as {client_id}")
            self.message_logger.log_system_event("user_connected",
                                                 f"{username} connected from {client_address[0]}")

            # Notify other users
            self.broadcast_message(
                client_id,
                {
                    'type': 'system',
                    'username': 'SERVER',
                    'content': f'{username} joined the chat',
                    'timestamp': datetime.now().isoformat()
                },
                exclude_sender=False
            )

            # Handle incoming messages
            while self.running:
                try:
                    encrypted_data = client_socket.recv(config.BUFFER_SIZE)
                    if not encrypted_data:
                        break

                    # Decrypt and parse message
                    decrypted_message = self.encryption_manager.decrypt(encrypted_data.decode('utf-8'))
                    message_obj = json.loads(decrypted_message)

                    # Log the message
                    self.message_logger.log_message(
                        client_id,
                        username,
                        message_obj.get('type', 'chat'),
                        message_obj.get('content', '')
                    )

                    # Add timestamp and sender
                    message_obj['username'] = username
                    message_obj['timestamp'] = datetime.now().isoformat()
                    message_obj['client_id'] = client_id

                    self.logger.debug(f"Message from {username}: {message_obj.get('content', '')[:50]}")

                    # Broadcast to all clients
                    self.broadcast_message(client_id, message_obj)

                except socket.timeout:
                    continue
                except Exception as e:
                    self.logger.error(f"Error handling message from {client_id}: {e}")
                    break

        except Exception as e:
            self.logger.error(f"Error in client handler for {client_id}: {e}")
        finally:
            self.disconnect_client(client_id, username, client_socket)

    def broadcast_message(self, sender_id, message, exclude_sender=True):
        """
        Broadcast encrypted message to all clients
        
        Args:
            sender_id: ID of the sender
            message: Message dictionary
            exclude_sender: If True, don't send to sender
        """
        # Encrypt message
        message_json = json.dumps(message)
        encrypted_message = self.encryption_manager.encrypt(message_json)

        with self.clients_lock:
            disconnected_clients = []

            for client_id, client_info in self.clients.items():
                if exclude_sender and client_id == sender_id:
                    continue

                try:
                    client_socket = client_info['socket']
                    client_socket.send(encrypted_message.encode('utf-8'))
                except Exception as e:
                    self.logger.warning(f"Failed to send to {client_id}: {e}")
                    disconnected_clients.append(client_id)

            # Remove disconnected clients
            for client_id in disconnected_clients:
                if client_id in self.clients:
                    del self.clients[client_id]

    def disconnect_client(self, client_id, username, client_socket):
        """
        Handle client disconnection
        
        Args:
            client_id: Client ID
            username: Client username
            client_socket: Client socket
        """
        try:
            client_socket.close()
        except:
            pass

        with self.clients_lock:
            if client_id in self.clients:
                del self.clients[client_id]

        if username:
            self.logger.info(f"User '{username}' ({client_id}) disconnected")
            self.message_logger.log_system_event("user_disconnected",
                                                 f"{username} disconnected")

            # Notify other users
            self.broadcast_message(
                client_id,
                {
                    'type': 'system',
                    'username': 'SERVER',
                    'content': f'{username} left the chat',
                    'timestamp': datetime.now().isoformat()
                },
                exclude_sender=False
            )

    def get_connected_users(self):
        """
        Get list of connected users
        
        Returns:
            List of usernames
        """
        with self.clients_lock:
            return [info['username'] for info in self.clients.values()]

    def stop(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        self.logger.info("Server stopped")
        self.message_logger.log_system_event("server_stopped", "Server shutdown")


def main():
    """Main function to run the server"""
    server = ChatServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.stop()


if __name__ == '__main__':
    main()
