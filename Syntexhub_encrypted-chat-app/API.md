# API Documentation

Complete API reference for the Encrypted Chat Application.

## Table of Contents

1. [EncryptionManager](#encryptionmanager)
2. [ChatServer](#chatserver)
3. [ChatClient](#chatclient)
4. [ChatLogger](#chatlogger)
5. [MessageLogger](#messagelogger)

---

## EncryptionManager

Located in `encryption.py`

Handles AES-256-CBC encryption and decryption with secure IV management.

### Constructor

```python
EncryptionManager(key=None)
```

**Parameters:**

- `key` (bytes, optional): 32-byte encryption key for AES-256. If None, uses pre-shared key from config.

**Example:**

```python
from encryption import EncryptionManager

# Using default pre-shared key
manager = EncryptionManager()

# Using custom key
custom_key = b'my_custom_key_32_bytes_long!!!!'
manager = EncryptionManager(key=custom_key)
```

### Methods

#### encrypt()

```python
encrypt(plaintext) -> str
```

Encrypts plaintext using AES-256-CBC with random IV.

**Parameters:**

- `plaintext` (str or bytes): Message to encrypt

**Returns:**

- str: Base64-encoded encrypted message (IV + ciphertext)

**Raises:**

- ValueError: If plaintext cannot be encoded

**Example:**

```python
manager = EncryptionManager()
message = "Hello, World!"
encrypted = manager.encrypt(message)
print(f"Encrypted: {encrypted}")
# Output: Encrypted: ABCDefg123...xyz== (Base64)
```

#### decrypt()

```python
decrypt(encoded_ciphertext) -> str
```

Decrypts ciphertext encrypted with `encrypt()` method.

**Parameters:**

- `encoded_ciphertext` (str): Base64-encoded encrypted message

**Returns:**

- str: Decrypted plaintext message

**Raises:**

- ValueError: If decryption fails or data is invalid

**Example:**

```python
manager = EncryptionManager()
encrypted = manager.encrypt("Secret message")
decrypted = manager.decrypt(encrypted)
print(decrypted)  # Output: Secret message
```

#### generate_key()

```python
@staticmethod
generate_key(password, salt=None) -> tuple[bytes, bytes]
```

Derives a cryptographic key from a password using PBKDF2.

**Parameters:**

- `password` (str or bytes): Password to derive key from
- `salt` (bytes, optional): Salt for key derivation. If None, generates random salt.

**Returns:**

- tuple: (key, salt) both as bytes

**Example:**

```python
password = "MySecurePassword123!"
key, salt = EncryptionManager.generate_key(password)

# Store salt for later use
# To derive same key again:
key_again, _ = EncryptionManager.generate_key(password, salt=salt)
assert key == key_again  # True
```

#### test_encryption()

```python
test_encryption() -> bool
```

Tests encryption/decryption functionality.

**Returns:**

- bool: True if encryption/decryption works correctly

**Example:**

```python
manager = EncryptionManager()
if manager.test_encryption():
    print("Encryption test passed!")
else:
    print("Encryption test failed!")
```

---

## ChatServer

Located in `server.py`

Multi-threaded TCP chat server with encrypted communication support.

### Constructor

```python
ChatServer(host=None, port=None)
```

**Parameters:**

- `host` (str, optional): Server host address (default: from config)
- `port` (int, optional): Server port (default: from config)

**Example:**

```python
from server import ChatServer

# Default configuration
server = ChatServer()

# Custom configuration
server = ChatServer(host='0.0.0.0', port=8080)
```

### Methods

#### start()

```python
start() -> None
```

Starts the server and begins accepting client connections. Runs until `stop()` is called or exception occurs.

**Behavior:**

- Listens for incoming connections
- Accepts clients in a loop
- Spawns handler thread for each client
- Logs all activities

**Example:**

```python
server = ChatServer()
try:
    server.start()
except KeyboardInterrupt:
    print("Shutting down...")
    server.stop()
```

#### handle_client()

```python
handle_client(client_socket, client_address, client_id) -> None
```

Handles individual client connection (runs in separate thread).

**Parameters:**

- `client_socket` (socket): Connected client socket
- `client_address` (tuple): Client address (host, port)
- `client_id` (str): Unique client identifier

**Behavior:**

- Receives encrypted messages
- Decrypts and parses JSON
- Broadcasts to other clients
- Logs messages
- Handles disconnection

#### broadcast_message()

```python
broadcast_message(sender_id, message, exclude_sender=True) -> None
```

Broadcasts encrypted message to all connected clients.

**Parameters:**

- `sender_id` (str): ID of sending client
- `message` (dict): Message dictionary to broadcast
- `exclude_sender` (bool, optional): If True, don't send to sender (default: True)

**Example:**

```python
server = ChatServer()
message = {
    'type': 'system',
    'username': 'SERVER',
    'content': 'Server message',
    'timestamp': '2025-12-26T10:30:00'
}
server.broadcast_message('server', message, exclude_sender=False)
```

#### get_connected_users()

```python
get_connected_users() -> list[str]
```

Returns list of currently connected usernames.

**Returns:**

- list: Usernames of all connected clients

**Example:**

```python
server = ChatServer()
# After server is started...
users = server.get_connected_users()
print(f"Connected users: {users}")  # ['alice', 'bob', 'charlie']
```

#### stop()

```python
stop() -> None
```

Stops the server and closes all connections.

**Behavior:**

- Sets running flag to False
- Closes server socket
- Disconnects all clients
- Logs shutdown

**Example:**

```python
server = ChatServer()
server.start()
# ... later ...
server.stop()
```

### Properties

- `running` (bool): True if server is running
- `clients` (dict): Dictionary of connected clients
- `encryption_manager` (EncryptionManager): Encryption manager instance
- `logger` (ChatLogger): Server logger instance
- `message_logger` (MessageLogger): Message logger instance

---

## ChatClient

Located in `client.py`

Client application for connecting to encrypted chat server.

### Constructor

```python
ChatClient(host=None, port=None, username=None)
```

**Parameters:**

- `host` (str, optional): Server host (default: from config)
- `port` (int, optional): Server port (default: from config)
- `username` (str, optional): Client username

**Example:**

```python
from client import ChatClient

client = ChatClient(host='localhost', port=5000, username='alice')
```

### Methods

#### connect()

```python
connect() -> None
```

Connects to the server and starts receiving messages in background thread.

**Raises:**

- Exception: If connection fails

**Example:**

```python
client = ChatClient(username='alice')
try:
    client.connect()
except Exception as e:
    print(f"Connection failed: {e}")
```

#### send_message()

```python
send_message(content) -> None
```

Sends encrypted chat message to server.

**Parameters:**

- `content` (str): Message content

**Example:**

```python
client = ChatClient(username='alice')
client.connect()
client.send_message("Hello, Bob!")
```

#### interactive_session()

```python
interactive_session() -> None
```

Runs interactive chat session (reads from stdin, sends messages).

**Behavior:**

- Prompts for user input
- Sends messages to server
- 'quit' command exits session
- Ctrl+C to force exit

**Example:**

```python
client = ChatClient(username='alice')
client.connect()
client.interactive_session()
```

#### disconnect()

```python
disconnect() -> None
```

Disconnects from server and stops message receiving.

**Example:**

```python
client = ChatClient(username='alice')
client.connect()
# ... chat ...
client.disconnect()
```

### Properties

- `connected` (bool): True if connected to server
- `running` (bool): True if client is running
- `username` (str): Client username

---

## ChatLogger

Located in `logging_utils.py`

System event logging with file and console output.

### Constructor

```python
ChatLogger(log_file=None, logger_name="ChatApp")
```

**Parameters:**

- `log_file` (str, optional): Path to log file
- `logger_name` (str, optional): Logger name (default: "ChatApp")

**Example:**

```python
from logging_utils import ChatLogger

logger = ChatLogger(log_file='./logs/app.log', logger_name='MyApp')
```

### Methods

#### info()

```python
info(message) -> None
```

Log informational message.

**Parameters:**

- `message` (str): Message to log

#### debug()

```python
debug(message) -> None
```

Log debug message.

**Parameters:**

- `message` (str): Message to log

#### warning()

```python
warning(message) -> None
```

Log warning message.

**Parameters:**

- `message` (str): Message to log

#### error()

```python
error(message) -> None
```

Log error message.

**Parameters:**

- `message` (str): Message to log

#### critical()

```python
critical(message) -> None
```

Log critical message.

**Parameters:**

- `message` (str): Message to log

**Example:**

```python
logger = ChatLogger()
logger.info("Application started")
logger.debug("Debug information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical error!")
```

---

## MessageLogger

Located in `logging_utils.py`

Chat message audit logging and retrieval.

### Constructor

```python
MessageLogger(log_file=None)
```

**Parameters:**

- `log_file` (str, optional): Path to message log file

**Example:**

```python
from logging_utils import MessageLogger

msg_logger = MessageLogger(log_file='./logs/messages.log')
```

### Methods

#### log_message()

```python
log_message(client_id, username, message_type, message_content) -> None
```

Logs a chat message.

**Parameters:**

- `client_id` (str): Unique client identifier
- `username` (str): Username of sender
- `message_type` (str): Type of message (chat, system, etc.)
- `message_content` (str): Message content

**Example:**

```python
msg_logger = MessageLogger()
msg_logger.log_message('client_001', 'alice', 'chat', 'Hello Bob!')
```

#### log_system_event()

```python
log_system_event(event_type, event_data) -> None
```

Logs a system event.

**Parameters:**

- `event_type` (str): Type of event (user_connected, user_disconnected, etc.)
- `event_data` (str): Event details

**Example:**

```python
msg_logger = MessageLogger()
msg_logger.log_system_event('user_connected', 'alice connected from 192.168.1.100')
```

#### get_chat_history()

```python
get_chat_history(limit=100) -> list[dict]
```

Retrieves recent chat history.

**Parameters:**

- `limit` (int, optional): Maximum messages to retrieve (default: 100)

**Returns:**

- list: List of message dictionaries

**Example:**

```python
msg_logger = MessageLogger()
history = msg_logger.get_chat_history(limit=50)
for msg in history:
    print(f"[{msg['timestamp']}] {msg['username']}: {msg['content']}")
```

---

## Message Format

### Chat Message (JSON)

```json
{
  "type": "chat",
  "username": "alice",
  "content": "Hello Bob!",
  "timestamp": "2025-12-26T10:30:45.123456",
  "client_id": "client_0001"
}
```

### System Message

```json
{
  "type": "system",
  "username": "SERVER",
  "content": "alice joined the chat",
  "timestamp": "2025-12-26T10:30:45.123456"
}
```

### Join Message

```json
{
  "type": "join",
  "username": "alice"
}
```

---

## Configuration

Located in `config.py`

### Key Configuration Variables

```python
# Server
SERVER_HOST = 'localhost'          # Server address
SERVER_PORT = 5000                 # Server port

# Encryption
ENCRYPTION_ALGORITHM = 'AES'       # Algorithm
KEY_SIZE = 32                      # 256-bit key (bytes)
IV_SIZE = 16                       # 128-bit IV (bytes)
BLOCK_SIZE = 16                    # AES block size (bytes)

# Keys
PRE_SHARED_KEY = b'...'            # 32-byte encryption key

# Network
BUFFER_SIZE = 4096                 # Socket buffer (bytes)
SOCKET_TIMEOUT = 5.0               # Timeout (seconds)
MAX_CONNECTIONS = 5                # Max queued connections

# Logging
LOG_DIR = './logs'                 # Log directory
SERVER_LOG_FILE = './logs/server.log'
CLIENT_LOG_FILE = './logs/client.log'
MESSAGE_LOG_FILE = './logs/messages.log'
```

---

## Example Programs

### Example 1: Custom Server

```python
from server import ChatServer

server = ChatServer(host='0.0.0.0', port=8080)
try:
    server.start()
except KeyboardInterrupt:
    server.stop()
```

### Example 2: Custom Client

```python
from client import ChatClient

client = ChatClient(host='localhost', port=8080, username='alice')
client.connect()
client.interactive_session()
```

### Example 3: Direct Encryption Usage

```python
from encryption import EncryptionManager

manager = EncryptionManager()

# Encrypt message
encrypted = manager.encrypt("Secret message")

# Decrypt message
decrypted = manager.decrypt(encrypted)

print(f"Original: Secret message")
print(f"Encrypted: {encrypted}")
print(f"Decrypted: {decrypted}")
```

### Example 4: Key Derivation

```python
from encryption import EncryptionManager

# Derive key from password
password = "MySecurePassword123!"
key, salt = EncryptionManager.generate_key(password)

# Use derived key
manager = EncryptionManager(key=key)
encrypted = manager.encrypt("Message with password-derived key")
decrypted = manager.decrypt(encrypted)
```

### Example 5: Message Logging

```python
from logging_utils import ChatLogger, MessageLogger

# System logging
system_logger = ChatLogger(log_file='./logs/app.log')
system_logger.info("Application started")

# Message logging
msg_logger = MessageLogger()
msg_logger.log_message('client_001', 'alice', 'chat', 'Hello!')
msg_logger.log_system_event('user_joined', 'alice connected')

# Retrieve history
history = msg_logger.get_chat_history(limit=50)
```

---

## Error Handling

### Common Exceptions

```python
# Encryption errors
try:
    decrypted = manager.decrypt("invalid_data")
except ValueError as e:
    print(f"Decryption failed: {e}")

# Connection errors
try:
    client.connect()
except ConnectionRefusedError:
    print("Server not running")
except socket.timeout:
    print("Connection timeout")

# File/IO errors
try:
    msg_logger = MessageLogger()
except IOError as e:
    print(f"File error: {e}")
```

---

## Performance Notes

- Encryption/Decryption: ~1-5ms per message
- Network latency: Depends on network
- Concurrent clients: Supports 10+
- Message buffer: 4096 bytes (configurable)
- Key derivation: ~100ms (PBKDF2 iterations)

---

## Version Information

- Python: 3.7+
- cryptography: 41.0.7+
- pycryptodome: 3.19.0+

---

**Last Updated**: December 26, 2025
