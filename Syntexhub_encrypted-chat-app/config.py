"""
Configuration for the encrypted chat application
"""

# Server Configuration
SERVER_HOST = 'localhost'
SERVER_PORT = 5000

# Encryption Configuration
ENCRYPTION_ALGORITHM = 'AES'
KEY_SIZE = 32  # 256-bit key for AES-256
IV_SIZE = 16   # 128-bit IV for AES
BLOCK_SIZE = 16  # AES block size

# Pre-shared key (in production, this should be securely managed)
PRE_SHARED_KEY = b'this_is_a_secret_256_bit_key!!!!'  # 32 bytes for AES-256

# Buffer size for socket communication
BUFFER_SIZE = 4096

# Logging Configuration
LOG_DIR = './logs'
SERVER_LOG_FILE = './logs/server.log'
CLIENT_LOG_FILE = './logs/client.log'
MESSAGE_LOG_FILE = './logs/messages.log'

# Timeout for socket operations (in seconds)
SOCKET_TIMEOUT = 5.0

# Maximum number of queued connections
MAX_CONNECTIONS = 5
