# Encrypted Chat Application - Development Instructions

## Project Overview
A Python-based client/server encrypted chat application with:
- AES-256-CBC encryption for all messages
- TCP socket communication
- Multiple concurrent client support
- Comprehensive logging system
- Secure IV handling for each message

## Project Setup Status
✅ Project structure created
✅ Core modules implemented (encryption, logging, server, client)
✅ Configuration system set up
✅ Requirements documented

## Installation & Running

### Install Dependencies
```bash
python3 -m pip install pycryptodome
```

### Start Server
```bash
python3 server.py
```

### Start Client(s)
```bash
python3 client.py Alice
python3 client.py Bob
```

## Key Files
- **server.py** - Multi-threaded chat server with message broadcasting
- **client.py** - Interactive chat client with background message receiver
- **encryption.py** - AES-256-CBC encryption/decryption module
- **logger.py** - Centralized logging for all components
- **config/config.py** - Configuration constants

## Important Security Features
- AES-256-CBC with PKCS7 padding
- Random IV generation for each message (prevents replay attacks)
- Thread-safe client management with locks
- Pre-shared key model (suitable for trusted networks)

## Configuration
Edit `config/config.py` to:
- Change SERVER_HOST and SERVER_PORT
- Modify the ENCRYPTION_KEY (must be 32 bytes for AES-256)
- Adjust BUFFER_SIZE or connection timeouts

## Logging
All activity is logged to:
- `logs/server.log` - Server events
- `logs/clients.log` - Client connections/disconnections
- `logs/messages.log` - Message metadata

## Testing
The application is ready to test:
1. Open Terminal 1 and run: `python3 server.py`
2. Open Terminal 2 and run: `python3 client.py Alice`
3. Open Terminal 3 and run: `python3 client.py Bob`
4. Send messages and observe encryption/decryption in action
