"""Configuration settings for encrypted chat application."""

# Server Configuration
SERVER_HOST = 'localhost'
SERVER_PORT = 5000

# Encryption Configuration
ENCRYPTION_KEY = b'0123456789abcdef0123456789abcdef'  # 32 bytes for AES-256
IV_SIZE = 16  # AES block size

# Logging Configuration
LOG_DIR = 'logs'
LOG_FILE_SERVER = 'logs/server.log'
LOG_FILE_CLIENTS = 'logs/clients.log'
LOG_FILE_MESSAGES = 'logs/messages.log'

# Buffer Configuration
BUFFER_SIZE = 4096
HEADER_SIZE = 4  # Size for message length header (4 bytes = up to 4GB)

# Connection Configuration
MAX_CLIENTS = 50
SOCKET_TIMEOUT = 300  # 5 minutes
KEEP_ALIVE_INTERVAL = 60  # 1 minute
