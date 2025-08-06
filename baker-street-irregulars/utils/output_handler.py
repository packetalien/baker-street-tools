"""
Output Handler Utility

Handles different output destinations for syslog messages:
- stdout: Print to console
- file: Save to file
- udp: Send via UDP socket
- tcp: Send via TCP socket
"""

import socket
import logging
from typing import Optional
import json

logger = logging.getLogger(__name__)


class OutputHandler:
    """Handles different output destinations for syslog messages."""
    
    def __init__(self, output_type: str, file_path: Optional[str] = None, server: Optional[str] = None):
        """Initialize the output handler."""
        logger.debug(f"Initializing OutputHandler with type: {output_type}, file_path: {file_path}, server: {server}")
        self.output_type = output_type
        self.file_path = file_path
        self.server = server
        self.socket = None
        
        if output_type in ['udp', 'tcp'] and server:
            logger.debug(f"Setting up socket for {output_type} to {server}")
            self._setup_socket()
        else:
            logger.debug(f"No socket setup required for output type: {output_type}")
        
        logger.info(f"OutputHandler initialized for {output_type}")
    
    def _setup_socket(self) -> None:
        """Setup socket for UDP/TCP communication."""
        logger.debug(f"Setting up socket for {self.output_type} to {self.server}")
        try:
            if ':' not in self.server:
                logger.error("Server format invalid - must be 'ip:port'")
                raise ValueError("Server must be in format 'ip:port'")
            
            host, port = self.server.split(':', 1)
            port = int(port)
            logger.debug(f"Parsed server address: host={host}, port={port}")
            
            if self.output_type == 'udp':
                logger.debug("Creating UDP socket")
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            else:  # tcp
                logger.debug("Creating TCP socket and connecting")
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.connect((host, port))
                logger.debug("TCP connection established")
            
            logger.info(f"Socket setup complete for {self.output_type} to {self.server}")
            
        except Exception as e:
            logger.error(f"Failed to setup socket: {e}")
            raise
    
    def send_message(self, message: str) -> None:
        """Send a message to the configured output destination."""
        logger.debug(f"Sending message via {self.output_type}")
        try:
            if self.output_type == 'stdout':
                logger.debug("Printing message to stdout")
                print(message)
                
            elif self.output_type == 'file':
                logger.debug(f"Writing message to file: {self.file_path}")
                self._write_to_file(message)
                
            elif self.output_type in ['udp', 'tcp']:
                logger.debug(f"Sending message via {self.output_type} socket")
                self._send_via_socket(message)
                
            else:
                logger.error(f"Unknown output type: {self.output_type}")
                raise ValueError(f"Unknown output type: {self.output_type}")
            
            logger.debug("Message sent successfully")
                
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            raise
    
    def _write_to_file(self, message: str) -> None:
        """Write message to file."""
        logger.debug(f"Writing message to file: {self.file_path}")
        if not self.file_path:
            logger.error("File path not specified for file output")
            raise ValueError("File path not specified for file output")
        
        try:
            with open(self.file_path, 'a', encoding='utf-8') as f:
                f.write(message + '\n')
            logger.debug(f"Successfully wrote message to {self.file_path}")
        except Exception as e:
            logger.error(f"Error writing to file {self.file_path}: {e}")
            raise
    
    def _send_via_socket(self, message: str) -> None:
        """Send message via socket."""
        logger.debug(f"Sending message via {self.output_type} socket")
        if not self.socket:
            logger.error("Socket not initialized")
            raise ValueError("Socket not initialized")
        
        try:
            if self.output_type == 'udp':
                host, port = self.server.split(':', 1)
                logger.debug(f"Sending UDP message to {host}:{port}")
                self.socket.sendto(message.encode('utf-8'), (host, int(port)))
            else:  # tcp
                logger.debug("Sending TCP message")
                self.socket.send((message + '\n').encode('utf-8'))
            
            logger.debug(f"Message sent successfully via {self.output_type}")
                
        except Exception as e:
            logger.error(f"Error sending via socket: {e}")
            raise
    
    def close(self) -> None:
        """Close any open connections."""
        if self.socket:
            logger.debug("Closing socket connection")
            try:
                self.socket.close()
                logger.debug("Socket closed successfully")
            except Exception as e:
                logger.warning(f"Error closing socket: {e}")
        else:
            logger.debug("No socket to close")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close() 