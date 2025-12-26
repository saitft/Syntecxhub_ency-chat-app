"""Logging module for chat application."""

import logging
import os
from datetime import datetime
from config.config import LOG_DIR, LOG_FILE_SERVER, LOG_FILE_CLIENTS, LOG_FILE_MESSAGES


class ChatLogger:
    """Centralized logging for chat application."""

    def __init__(self):
        """Initialize loggers for different components."""
        # Create log directory if it doesn't exist
        os.makedirs(LOG_DIR, exist_ok=True)

        # Server logger
        self.server_logger = self._create_logger(
            'server', LOG_FILE_SERVER, logging.INFO
        )

        # Clients logger
        self.clients_logger = self._create_logger(
            'clients', LOG_FILE_CLIENTS, logging.INFO
        )

        # Messages logger
        self.messages_logger = self._create_logger(
            'messages', LOG_FILE_MESSAGES, logging.INFO
        )

    @staticmethod
    def _create_logger(name: str, log_file: str, level=logging.INFO) -> logging.Logger:
        """
        Create a logger with file handler.
        
        Args:
            name: Logger name
            log_file: Path to log file
            level: Logging level
            
        Returns:
            logging.Logger: Configured logger
        """
        logger = logging.getLogger(name)
        logger.setLevel(level)

        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # Add handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        return logger

    def log_server_event(self, message: str, level=logging.INFO):
        """Log server-related events."""
        self.server_logger.log(level, message)

    def log_client_event(self, message: str, level=logging.INFO):
        """Log client-related events."""
        self.clients_logger.log(level, message)

    def log_message(self, sender: str, recipient: str, message_type: str):
        """Log encrypted messages with metadata."""
        self.messages_logger.info(
            f"Sender: {sender} | Recipient: {recipient} | Type: {message_type}"
        )


# Global logger instance
chat_logger = ChatLogger()
