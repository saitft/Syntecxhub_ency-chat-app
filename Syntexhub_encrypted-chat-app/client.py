"""
Encrypted Chat Client
Connects to the chat server and communicates with encryption
"""

import socket
import threading
import json
import sys
from datetime import datetime
import config
from encryption import EncryptionManager
from logging_utils import ChatLogger


class ChatClient:
    """
    Chat client with encrypted communication
    """

    def __init__(self, host=None, port=None, username=None):
        """
        Initialize chat client
        
        Args:
            host: Server host (default from config)
            port: Server port (default from config)
            username: Username for the chat
        """
        self.host = host or config.SERVER_HOST
        self.port = port or config.SERVER_PORT
        self.username = username
        self.socket = None
        self.encryption_manager = EncryptionManager()
        self.logger = ChatLogger(log_file=config.CLIENT_LOG_FILE, logger_name='ChatClient')
        self.running = False
        self.connected = False

    def connect(self):
        """Connect to the server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.socket.settimeout(config.SOCKET_TIMEOUT)
            self.connected = True
            self.running = True

            self.logger.info(f"Connected to server at {self.host}:{self.port}")

            # Send username
            initial_message = {
                'type': 'join',
                'username': self.username
            }
            self._send_message(initial_message)

            # Start receiving messages
            receive_thread = threading.Thread(target=self._receive_messages, daemon=True)
            receive_thread.start()

            print(f"\nConnected to {self.host}:{self.port} as '{self.username}'")
            print("Type messages to send. Type 'quit' to exit.\n")

        except Exception as e:
            self.logger.error(f"Connection error: {e}")
            self.connected = False
            print(f"Error connecting to server: {e}")
            raise

    def _send_message(self, message_obj):
        """
        Send encrypted message to server
        
        Args:
            message_obj: Message dictionary
        """
        try:
            message_json = json.dumps(message_obj)
            encrypted_message = self.encryption_manager.encrypt(message_json)
            self.socket.send(encrypted_message.encode('utf-8'))
        except Exception as e:
            self.logger.error(f"Error sending message: {e}")
            print(f"Error sending message: {e}")

    def _receive_messages(self):
        """Receive and display messages from server"""
        while self.running and self.connected:
            try:
                encrypted_data = self.socket.recv(config.BUFFER_SIZE)
                if not encrypted_data:
                    break

                # Decrypt and parse message
                decrypted_message = self.encryption_manager.decrypt(encrypted_data.decode('utf-8'))
                message_obj = json.loads(decrypted_message)

                # Display message
                self._display_message(message_obj)

            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    self.logger.error(f"Error receiving message: {e}")
                break

        self.connected = False

    def _display_message(self, message_obj):
        """
        Display received message in formatted way
        
        Args:
            message_obj: Message dictionary
        """
        msg_type = message_obj.get('type', 'chat')
        username = message_obj.get('username', 'Unknown')
        content = message_obj.get('content', '')
        timestamp = message_obj.get('timestamp', '')

        # Format timestamp
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime('%H:%M:%S')
            except:
                time_str = ''
        else:
            time_str = ''

        if msg_type == 'system':
            print(f"\n>>> {content}")
        else:
            print(f"[{time_str}] {username}: {content}")

    def send_message(self, content):
        """
        Send a chat message
        
        Args:
            content: Message content
        """
        if not self.connected:
            print("Not connected to server")
            return

        message_obj = {
            'type': 'chat',
            'content': content
        }
        self._send_message(message_obj)

    def interactive_session(self):
        """Run interactive chat session"""
        try:
            while self.running:
                try:
                    user_input = input("> ").strip()

                    if not user_input:
                        continue

                    if user_input.lower() == 'quit':
                        break

                    self.send_message(user_input)

                except KeyboardInterrupt:
                    break
                except EOFError:
                    break

        except Exception as e:
            self.logger.error(f"Session error: {e}")
        finally:
            self.disconnect()

    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.connected = False
        self.logger.info(f"Disconnected from {self.host}:{self.port}")
        print("\nDisconnected from server")


def main():
    """Main function to run the client"""
    if len(sys.argv) < 2:
        print("Usage: python client.py <username> [host] [port]")
        print("Example: python client.py alice localhost 5000")
        sys.exit(1)

    username = sys.argv[1]
    host = sys.argv[2] if len(sys.argv) > 2 else config.SERVER_HOST
    port = int(sys.argv[3]) if len(sys.argv) > 3 else config.SERVER_PORT

    client = ChatClient(host=host, port=port, username=username)

    try:
        client.connect()
        client.interactive_session()
    except KeyboardInterrupt:
        print("\nExiting...")
        client.disconnect()
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
