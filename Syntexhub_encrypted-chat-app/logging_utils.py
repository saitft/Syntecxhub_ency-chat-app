"""
Logging utilities for the encrypted chat application
Handles message logging and system logging
"""

import os
import logging
from datetime import datetime
import config


class ChatLogger:
    """
    Handles logging for the chat application
    """

    def __init__(self, log_file=None, logger_name="ChatApp"):
        """
        Initialize logger
        
        Args:
            log_file: Path to log file
            logger_name: Name of the logger
        """
        self.log_file = log_file or config.SERVER_LOG_FILE
        self.logger_name = logger_name
        self.logger = self._setup_logger()

    def _setup_logger(self):
        """
        Setup and configure logger
        
        Returns:
            Configured logger instance
        """
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

        logger = logging.getLogger(self.logger_name)
        logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        logger.handlers.clear()

        # Create formatters
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # File handler
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger

    def info(self, message):
        """Log info level message"""
        self.logger.info(message)

    def debug(self, message):
        """Log debug level message"""
        self.logger.debug(message)

    def warning(self, message):
        """Log warning level message"""
        self.logger.warning(message)

    def error(self, message):
        """Log error level message"""
        self.logger.error(message)

    def critical(self, message):
        """Log critical level message"""
        self.logger.critical(message)


class MessageLogger:
    """
    Specialized logger for chat messages
    Logs all messages for audit and recovery purposes
    """

    def __init__(self, log_file=None):
        """
        Initialize message logger
        
        Args:
            log_file: Path to message log file
        """
        self.log_file = log_file or config.MESSAGE_LOG_FILE
        self._ensure_log_file_exists()

    def _ensure_log_file_exists(self):
        """Create log file and directory if they don't exist"""
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                f.write("timestamp,client_id,username,message_type,message_content\n")

    def log_message(self, client_id, username, message_type, message_content):
        """
        Log a chat message
        
        Args:
            client_id: Unique client identifier
            username: Username of the sender
            message_type: Type of message (chat, system, etc.)
            message_content: The actual message content
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        
        # Escape quotes in content
        escaped_content = message_content.replace('"', '""')
        
        log_entry = f'{timestamp},{client_id},"{username}",{message_type},"{escaped_content}"\n'
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"Error writing to message log: {e}")

    def log_system_event(self, event_type, event_data):
        """
        Log a system event (user connected, disconnected, etc.)
        
        Args:
            event_type: Type of event
            event_data: Event details
        """
        self.log_message("SYSTEM", "SYSTEM", event_type, event_data)

    def get_chat_history(self, limit=100):
        """
        Retrieve recent chat history
        
        Args:
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of message dictionaries
        """
        messages = []
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                # Skip header and process from the end
                for line in lines[-limit-1:-1] if len(lines) > 1 else []:
                    parts = line.strip().split(',', 4)
                    if len(parts) >= 5:
                        messages.append({
                            'timestamp': parts[0],
                            'client_id': parts[1],
                            'username': parts[2].strip('"'),
                            'type': parts[3],
                            'content': parts[4].strip('"')
                        })
        except Exception as e:
            print(f"Error reading message log: {e}")
        
        return messages


if __name__ == '__main__':
    # Test the loggers
    system_logger = ChatLogger(log_file='./logs/test.log', logger_name='TestLogger')
    system_logger.info("This is a test info message")
    system_logger.debug("This is a test debug message")
    system_logger.error("This is a test error message")
    
    msg_logger = MessageLogger(log_file='./logs/test_messages.log')
    msg_logger.log_message("client_001", "alice", "chat", "Hello, Bob!")
    msg_logger.log_message("client_002", "bob", "chat", "Hi Alice!")
    msg_logger.log_system_event("user_connected", "alice connected from 192.168.1.100")
    
    print("\nMessage history:")
    history = msg_logger.get_chat_history()
    for msg in history:
        print(msg)
