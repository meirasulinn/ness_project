"""
Logger Configuration - Centralized Logging
Provides consistent logging across the framework
"""
import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


class LoggerConfig:
    """
    Centralized Logger Configuration
    Provides consistent logging format and handlers
    """
    
    _loggers = {}
    
    @staticmethod
    def get_logger(name: str, log_file: Optional[str] = None) -> logging.Logger:
        """
        Get or create a logger with specified name
        
        Args:
            name: Logger name (usually __name__ of the module)
            log_file: Optional log file path
            
        Returns:
            Configured logger instance
        """
        if name in LoggerConfig._loggers:
            return LoggerConfig._loggers[name]
        
        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if logger.handlers:
            return logger
        
        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - [%(levelname)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # File Handler
        if log_file is None:
            log_dir = Path(__file__).parent.parent / "reports"
            log_dir.mkdir(exist_ok=True)
            log_file = log_dir / f"automation_{datetime.now().strftime('%Y%m%d')}.log"
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - [%(levelname)s] - [%(filename)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        LoggerConfig._loggers[name] = logger
        return logger
    
    @staticmethod
    def set_level(logger: logging.Logger, level: str) -> None:
        """
        Set logging level
        
        Args:
            logger: Logger instance
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        logger.setLevel(level_map.get(level.upper(), logging.INFO))
