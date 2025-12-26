# Encrypted Chat Application

A secure client-server chat application with end-to-end message encryption using AES-256-CBC. This application demonstrates cryptographic best practices, multi-client handling, and message logging for audit trails.

## Features

✅ **AES-256-CBC Encryption**: All messages are encrypted using 256-bit AES in CBC mode
✅ **Multi-Client Support**: Handles multiple concurrent client connections using threading
✅ **Secure IV Usage**: Random initialization vectors (IVs) generated for each message
✅ **Pre-shared Key**: Symmetric encryption with pre-shared secret key
✅ **Key Derivation**: Support for deriving keys from passwords using PBKDF2
✅ **Message Logging**: Complete audit trail of all messages and system events
✅ **Broadcast Messaging**: Messages sent to all connected clients
✅ **TCP Socket Communication**: Reliable message delivery using TCP sockets
✅ **PKCS7 Padding**: Proper message padding implementation
✅ **Error Handling**: Comprehensive error handling and logging

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start Server

```bash
python server.py
```

### 3. Start Clients (in separate terminals)

```bash
python client.py alice
python client.py bob
python client.py charlie
```

### 4. Chat!

Simply type messages in each client terminal.

### 5. View Logs

```bash
python message_viewer.py all           # View all messages
python message_viewer.py user alice    # View alice's messages
python message_viewer.py stats         # View statistics
```

## Core Components

### encryption.py

AES-256-CBC encryption/decryption with:

- 256-bit encryption keys
- Random 128-bit IV per message
- PKCS7 padding
- PBKDF2 key derivation support

### server.py

Multi-threaded chat server:

- Handles concurrent clients
- Broadcasts encrypted messages
- Manages connections and state
- Comprehensive logging

### client.py

Interactive chat client:

- Encrypted TCP connection
- Real-time message receiving
- User-friendly interface

### logging_utils.py

Complete audit trail:

- System event logging
- Message history (CSV format)
- Search and export capabilities

### message_viewer.py

Log analysis utility:

- View all messages
- Filter by user
- Search functionality
- Export to JSON

## Key Features

### ✅ Security

- AES-256-CBC encryption for all messages
- Cryptographically secure random IVs
- PKCS7 padding implementation
- PBKDF2 key derivation (100,000 iterations)

### ✅ Multi-Client Support

- Thread-based concurrent handling
- Thread-safe client management
- Graceful connection handling
- Automatic client disconnection

### ✅ Message Logging

- CSV-based message storage
- System event tracking
- Complete audit trail
- Searchable history

### ✅ Reliability

- TCP socket communication
- Error handling and recovery
- Connection state management
- Comprehensive logging

## Encryption Details

### Algorithm: AES-256-CBC

**Message Encryption Flow:**

```
Plaintext (JSON)
    ↓
[Random 128-bit IV generated]
    ↓
[Plaintext padded with PKCS7]
    ↓
[AES-256-CBC encryption using IV]
    ↓
[IV + Ciphertext combined]
    ↓
[Base64 encoded for transport]
    ↓
Encrypted Message (sent over network)
```

**Message Decryption Flow:**

```
Encrypted Message (Base64)
    ↓
[Base64 decoded]
    ↓
[Extract IV (first 16 bytes)]
    ↓
[AES-256-CBC decryption using extracted IV]
    ↓
[PKCS7 padding removed]
    ↓
[JSON parsed]
    ↓
Plaintext (JSON object)
```

### Key Points

- **Random IV**: Each message has a unique IV, preventing pattern analysis
- **IV Size**: 128-bit (16 bytes) - standard for AES
- **Key Size**: 256-bit (32 bytes) - strong cryptographic strength
- **Block Size**: 16 bytes - AES standard
- **Padding**: PKCS7 - industry standard

## File Structure

```
Syntexhub_encrypted-chat-app/
├── README.md                 # Documentation
├── requirements.txt          # Dependencies
├── config.py                 # Configuration
├── encryption.py             # AES-256-CBC implementation
├── server.py                 # Chat server
├── client.py                 # Chat client
├── logging_utils.py          # Logging system
├── message_viewer.py         # Log viewer
├── tests.py                  # Test suite
└── logs/                     # Auto-created
    ├── server.log
    ├── client.log
    └── messages.log
```

## Configuration

Edit `config.py` to customize:

```python
SERVER_HOST = 'localhost'    # Server address
SERVER_PORT = 5000           # Server port
KEY_SIZE = 32                # AES-256 key size (bytes)
IV_SIZE = 16                 # IV size (bytes)
BLOCK_SIZE = 16              # AES block size (bytes)
BUFFER_SIZE = 4096           # Socket buffer size
MAX_CONNECTIONS = 5          # Max queued connections
SOCKET_TIMEOUT = 5.0         # Socket timeout (seconds)
```

## Testing

Run comprehensive test suite:

```bash
python tests.py
```

Tests cover:

- Encryption/decryption accuracy
- Various message sizes
- JSON message handling
- Key derivation
- Padding verification
- Logging functionality
- Multi-encryption IV randomness

## Security Considerations

### ✅ Implemented Best Practices

- Cryptographically secure random IVs
- Proper key and IV sizes
- PKCS7 padding
- Base64 safe transport encoding
- Thread-safe operations
- Comprehensive audit logging

### ⚠️ Production Considerations

- Pre-shared key (consider HSM/KMS)
- No message authentication (consider AEAD/HMAC)
- No sender authentication (consider digital signatures)
- No key rotation (implement for long-running sessions)
- No Perfect Forward Secrecy (consider ephemeral keys)

## Message Format

All messages are JSON objects encrypted with AES-256-CBC:

```json
{
  "type": "chat",
  "username": "alice",
  "content": "Hello everyone!",
  "timestamp": "2025-12-26T10:30:45.123456",
  "client_id": "client_0001"
}
```

## Logging

The application creates three log files in the `logs/` directory:

1. **server.log** - Server events (starts, stops, connections, errors)
2. **client.log** - Client connection and communication events
3. **messages.log** - Complete message history (CSV format, searchable)

## Usage Examples

### Basic Setup

```bash
# Terminal 1: Start server
python server.py

# Terminal 2: Start client 1
python client.py alice

# Terminal 3: Start client 2
python client.py bob
```

### View Chat History

```bash
# View all messages
python message_viewer.py all

# View alice's messages only
python message_viewer.py user alice

# View chat statistics
python message_viewer.py stats

# Search for messages
python message_viewer.py search "hello"

# Export to JSON
python message_viewer.py export chat_history.json
```

## Troubleshooting

**Connection refused?**

- Make sure server is running: `python server.py`
- Check host and port match in config

**Decryption failed?**

- All clients must use the same encryption key in config.py
- Verify network isn't corrupting messages

**Permission denied (logs)?**

- Create logs directory: `mkdir logs`
- Ensure directory is writable

**Tests failing?**

- Install all dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (3.7+)

## Performance

- Encryption/Decryption: ~1-5ms per message
- Supports 10+ concurrent clients
- Message size: up to 4096 bytes (configurable)

## Future Enhancements

1. TLS/SSL for transport encryption
2. AES-GCM for message authentication
3. Digital signatures for sender verification
4. Key exchange protocols (Diffie-Hellman)
5. Per-user encryption keys
6. Persistent message database
7. Web client (WebSockets)
8. User authentication system
9. Message compression
10. Connection persistence

## License

Educational project for Syntexhub internship.

---

**Created**: December 26, 2025
