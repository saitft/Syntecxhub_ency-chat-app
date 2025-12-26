# Encrypted Chat Application

A Python-based client/server chat application with end-to-end encryption using AES-256-CBC, TCP sockets, and support for multiple concurrent clients.

## Features

- **AES-256-CBC Encryption**: All messages are encrypted before transmission
- **Secure IV Handling**: Random, unpredictable initialization vector (IV) for each message
- **TCP Socket Communication**: Reliable stream-based communication
- **Multiple Client Support**: Handles multiple concurrent clients with threading
- **Message Broadcasting**: All clients receive messages from other clients
- **Comprehensive Logging**: Server events, client connections, and message tracking
- **Pre-shared Key**: Uses a shared symmetric key for encryption/decryption

## Project Structure

```
├── server.py              # Multi-threaded chat server
├── client.py              # Interactive chat client
├── encryption.py          # AES-256-CBC encryption module
├── logger.py              # Centralized logging
├── config/
│   └── config.py          # Configuration settings
├── logs/                  # Log directory (auto-created)
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Requirements

- Python 3.7+
- pycryptodome (for AES encryption)

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Edit `config/config.py` to customize:

- Server host and port
- Encryption key (must be 32 bytes for AES-256)
- Buffer sizes and timeouts
- Log file locations

**Important**: All clients and server must use the same encryption key.

### Default Configuration

- **Server**: `localhost:5000`
- **Encryption**: AES-256-CBC (32-byte key)
- **Max Clients**: 50
- **Key**: `0123456789abcdef0123456789abcdef`

## Usage

### Starting the Server

```bash
python server.py
```

The server will:

- Start listening on localhost:5000
- Log all events to `logs/server.log`
- Handle client connections concurrently
- Broadcast messages to all connected clients

### Starting Clients

In separate terminals:

```bash
# Client 1
python client.py Alice

# Client 2
python client.py Bob

# Client 3
python client.py Charlie
```

Each client will:

- Connect to the server
- Send a username
- Display server welcome message
- Allow interactive message input

### Interactive Commands

```
username> Hello everyone
username> How is everyone doing?
username> quit          # Exit the chat
```

## How It Works

### Encryption Process

1. **Message Preparation**: User input is taken as plaintext
2. **IV Generation**: A random 16-byte IV is generated for each message
3. **Padding**: Plaintext is PKCS7-padded to 16-byte blocks
4. **Encryption**: AES-256-CBC encrypts padded plaintext using the shared key
5. **Transmission**: IV + Ciphertext is sent (IV is not secret, but unpredictable)

### Decryption Process

1. **IV Extraction**: First 16 bytes of encrypted data contain the IV
2. **Decryption**: AES-256-CBC decrypts the remaining bytes using IV and key
3. **Unpadding**: PKCS7 padding is removed
4. **Display**: Plaintext is decoded and displayed to the user

### Message Protocol

```
[4 bytes: Length Header] [Encrypted Message]
                          ├─ 16 bytes: IV
                          └─ N bytes: Ciphertext
```

### Concurrency

- **Server**: Uses threading to handle each client connection independently
- **Client**: Separate thread handles incoming messages while main thread handles user input
- **Thread Safety**: Server uses locks to protect shared client list

## Logging

Three log files track different aspects:

1. **`logs/server.log`**: Server startup, shutdown, and errors
2. **`logs/clients.log`**: Client connections, disconnections, and events
3. **`logs/messages.log`**: Message metadata (sender, recipient, type)

All logs include timestamps and severity levels (INFO, WARNING, ERROR).

## Security Features

✓ AES-256-CBC encryption (strong symmetric cipher)
✓ Random IV for each message (prevents pattern analysis)
✓ PKCS7 padding (prevents padding oracle attacks)
✓ Pre-shared key model (suitable for trusted networks)
✓ No plaintext transmission

## Limitations & Notes

- **Pre-shared Key**: Uses a pre-shared symmetric key. For production, consider key exchange (Diffie-Hellman, ECDH)
- **Authentication**: No client authentication (all clients use same key)
- **Integrity**: No message authentication code (MAC) or HMAC for integrity checking
- **Perfect Forward Secrecy**: Not implemented (compromised key compromises all past messages)

## Example Session

```
Terminal 1 (Server):
$ python server.py
2025-12-26 10:15:23 - server - INFO - Server started. Listening on localhost:5000

Terminal 2 (Client 1):
$ python client.py Alice
2025-12-26 10:15:30 - clients - INFO - Client 1 (Alice) connected
[SERVER] Bob joined the chat
Alice> Hello Bob!

Terminal 3 (Client 2):
$ python client.py Bob
2025-12-26 10:15:35 - clients - INFO - Client 2 (Bob) connected
[SERVER] Alice joined the chat
[Alice] Hello Bob!
Bob> Hi Alice! How are you?
```

## Troubleshooting

**Connection Refused**: Ensure server is running on the correct host/port
**Decryption Error**: Check that all clients use the same encryption key
**Slow Messages**: May be normal for large messages; check logs for errors
**Connection Timeout**: Increase `SOCKET_TIMEOUT` in `config/config.py`

## Future Enhancements

- [ ] Diffie-Hellman key exchange for dynamic key negotiation
- [ ] HMAC for message integrity verification
- [ ] User authentication with passwords
- [ ] Private messaging between specific users
- [ ] Message history persistence
- [ ] TLS/SSL layer for additional security
- [ ] Async I/O with asyncio instead of threading
- [ ] Client list display
- [ ] Room/group support

## License

This is an educational project for learning encryption and socket programming.
