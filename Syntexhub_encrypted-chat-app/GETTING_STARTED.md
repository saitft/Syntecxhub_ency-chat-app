# Getting Started with Encrypted Chat Application

This guide will help you get the encrypted chat application running in minutes.

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Terminal/Command line access
- At least 2 terminal windows (one for server, at least one for clients)

## Step 1: Install Dependencies

From the project directory, run:

```bash
pip install -r requirements.txt
```

This installs:

- `cryptography` - For AES encryption
- `pycryptodome` - Additional crypto utilities

**Verify installation:**

```bash
python -c "from cryptography.hazmat.primitives.ciphers import Cipher; print('✓ Cryptography installed')"
```

## Step 2: Create Logs Directory

The application automatically creates this, but you can create it manually:

```bash
mkdir -p logs
```

## Step 3: Start the Server

In **Terminal 1**, run:

```bash
python server.py
```

Expected output:

```
2025-12-26 10:30:45,123 - ChatServer - INFO - Server started on localhost:5000
```

The server is now listening for client connections on `localhost:5000`.

## Step 4: Start Client(s)

In **Terminal 2** (and additional terminals for more clients):

```bash
python client.py alice
```

Replace `alice` with any username you want.

Expected output:

```
Connected to localhost:5000 as 'alice'
Type messages to send. Type 'quit' to exit.

>
```

**Start more clients:**

```bash
# Terminal 3
python client.py bob

# Terminal 4
python client.py charlie
```

## Step 5: Chat!

In any client terminal, type a message and press Enter:

```
> Hello everyone!
> This is my first encrypted message!
```

All other clients will see your message, encrypted/decrypted automatically.

**Special commands:**

- Type `quit` or `exit` to disconnect
- Press Ctrl+C to force disconnect

## Step 6: View Chat Logs

In a new terminal, view the chat history:

### View all messages:

```bash
python message_viewer.py all
```

Output example:

```
================================================================================
CHAT MESSAGE LOG
================================================================================

[2025-12-26 10:30:45.123] alice: Hello everyone!
[2025-12-26 10:30:46.456] bob: Hi Alice!
[2025-12-26 10:30:47.789] charlie: Hey there!

================================================================================
```

### View messages from a specific user:

```bash
python message_viewer.py user alice
```

### View statistics:

```bash
python message_viewer.py stats
```

Output example:

```
============================================================
CHAT STATISTICS
============================================================

Total messages: 12
Unique users: 3

Messages per user:
  alice                    5 messages
    First: 2025-12-26 10:30:45.123
    Last:  2025-12-26 10:31:20.789
  bob                      4 messages
    First: 2025-12-26 10:30:46.456
    Last:  2025-12-26 10:31:15.234
  charlie                  3 messages
    First: 2025-12-26 10:30:47.789
    Last:  2025-12-26 10:31:10.567

============================================================
```

### Search messages:

```bash
python message_viewer.py search "hello"
```

### Export to JSON:

```bash
python message_viewer.py export chat_history.json
```

## Step 7: Run Tests (Optional)

To verify everything is working correctly:

```bash
python tests.py
```

This runs comprehensive tests on:

- Encryption and decryption
- Key derivation
- Message padding
- Logging system

## Complete Example Session

Here's a complete walkthrough:

**Terminal 1 (Server):**

```bash
$ python server.py
2025-12-26 10:30:00,000 - ChatServer - INFO - Server started on localhost:5000
2025-12-26 10:30:05,123 - ChatServer - INFO - New connection from ('127.0.0.1', 54321) (ID: client_0001)
2025-12-26 10:30:05,234 - ChatServer - INFO - User 'alice' connected as client_0001
```

**Terminal 2 (Client Alice):**

```bash
$ python client.py alice
Connected to localhost:5000 as 'alice'
Type messages to send. Type 'quit' to exit.

>>> alice joined the chat
> Hello Bob and Charlie!
[10:30:10] bob: Hi Alice!
[10:30:11] charlie: Hey Alice!
> How are you both doing?
[10:30:15] bob: I'm doing great!
> quit
Disconnected from server
```

**Terminal 3 (Client Bob):**

```bash
$ python client.py bob
Connected to localhost:5000 as 'bob'
Type messages to send. Type 'quit' to exit.

>>> bob joined the chat
>>> alice joined the chat
[10:30:08] alice: Hello Bob and Charlie!
> Hi Alice!
[10:30:11] charlie: Hey Alice!
> I'm doing great!
```

**Terminal 4 (View Logs):**

```bash
$ python message_viewer.py all

================================================================================
CHAT MESSAGE LOG
================================================================================

[2025-12-26 10:30:05.123] >>> SYSTEM: alice joined the chat
[2025-12-26 10:30:05.234] >>> SYSTEM: bob joined the chat
[2025-12-26 10:30:08.456] alice: Hello Bob and Charlie!
[2025-12-26 10:30:10.789] bob: Hi Alice!
[2025-12-26 10:30:11.012] charlie: Hey Alice!
[2025-12-26 10:30:15.345] alice: How are you both doing?
[2025-12-26 10:30:20.678] bob: I'm doing great!
[2025-12-26 10:30:25.901] alice disconnected

================================================================================
```

## Configuration

To customize the application, edit `config.py`:

```python
# Change server port
SERVER_PORT = 8080

# Change encryption key
PRE_SHARED_KEY = b'your_new_secret_256_bit_key!!!!'

# Change buffer size
BUFFER_SIZE = 8192

# Change log file location
SERVER_LOG_FILE = './logs/my_server.log'
```

Then restart the server for changes to take effect.

## Troubleshooting

### Issue: "Connection refused"

**Solution:**

- Make sure server is running in Terminal 1
- Check that port 5000 is not in use: `lsof -i :5000` (macOS/Linux)
- Try a different port in `config.py`

### Issue: "Decryption failed"

**Solution:**

- All clients must use the same `PRE_SHARED_KEY` in `config.py`
- Check that `encryption.py` hasn't been modified
- Restart all clients

### Issue: "Permission denied" for logs

**Solution:**

- Create logs directory: `mkdir logs`
- Ensure directory is writable: `chmod 755 logs`

### Issue: "ModuleNotFoundError: No module named 'cryptography'"

**Solution:**

- Install dependencies: `pip install -r requirements.txt`
- Verify Python version: `python --version` (must be 3.7+)

### Issue: "No module named 'X'" for other modules

**Solution:**

- Make sure you're in the project directory
- Reinstall dependencies: `pip install -r requirements.txt`
- Try Python 3: `python3` instead of `python`

## Understanding the Encryption

### How Messages Are Encrypted

1. **User types message** → "Hello Bob!"
2. **JSON format** → `{"type": "chat", "content": "Hello Bob!", ...}`
3. **Random IV generated** → 128-bit cryptographically secure random value
4. **AES-256-CBC encryption** → Using pre-shared key + random IV
5. **Base64 encoding** → Convert binary to text for network transmission
6. **Sent to server** → Over TCP socket
7. **Server broadcasts** → To all other clients
8. **Clients decrypt** → Extract IV, decrypt using AES-256-CBC
9. **JSON parsed** → Extract content and display

**Key Security Points:**

- ✓ Each message has unique IV (prevents pattern analysis)
- ✓ 256-bit encryption key (strong security)
- ✓ PKCS7 padding (prevents padding oracle attacks)
- ✓ TCP connection (ensures message order)

## Advanced Features

### Using Custom Keys

See `examples.py` for advanced usage:

```bash
python examples.py
```

This runs 8 examples showing:

- Basic encryption/decryption
- Password-derived keys
- JSON message encryption
- Multiple encryptions with random IVs
- Message logging
- Various message sizes
- Unicode support
- Custom keys

### Creating a Custom Application

```python
from encryption import EncryptionManager
from server import ChatServer
from client import ChatClient

# Start custom server
server = ChatServer(host='0.0.0.0', port=8080)
server.start()

# Start custom client
client = ChatClient(host='192.168.1.100', port=8080, username='alice')
client.connect()
client.interactive_session()
```

## Security Notes

### ✅ Secure Aspects

- AES-256-CBC encryption
- Random IVs for each message
- Proper PKCS7 padding
- Base64 safe transport
- Thread-safe server
- Complete audit logging

### ⚠️ Not Recommended for Production (without enhancements)

- Pre-shared key (not individual per-user)
- No message authentication (no integrity checking)
- No sender verification (no digital signatures)
- No key rotation
- No Perfect Forward Secrecy

For production use, consider:

1. TLS/SSL for transport encryption
2. AES-GCM for authenticated encryption
3. Digital signatures for sender verification
4. Key management systems (HSM/KMS)
5. Regular key rotation
6. Database encryption for message storage

## Next Steps

1. **Explore the code:**

   - Read `encryption.py` to understand AES-256-CBC implementation
   - Read `server.py` to see multi-client handling
   - Read `logging_utils.py` to understand message logging

2. **Run examples:**

   - Execute `python examples.py`
   - Try different configurations in `config.py`

3. **Extend the application:**

   - Add user authentication
   - Implement TLS/SSL
   - Add database support
   - Create a web interface

4. **Learn cryptography:**
   - Study the encryption implementation
   - Understand PKCS7 padding
   - Learn about IV and why it matters
   - Study AES-CBC mode

## Support

For issues or questions:

1. Check `README.md` for detailed documentation
2. Review `examples.py` for usage patterns
3. Check server/client logs in `logs/` directory
4. Run tests: `python tests.py`

---

Happy chatting! 🔒
