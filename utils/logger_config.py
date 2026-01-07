
import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

class LoggerConfig:
    
    
    _loggers = {}
    
    @staticmethod
    def get_logger(name: str, log_file: Optional[str] = None) -> logging.Logger:
        
        if name in LoggerConfig._loggers:
            return LoggerConfig._loggers[name]
        
        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)
        
        if logger.handlers:
            return logger
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - [%(levelname)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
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
        
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        logger.setLevel(level_map.get(level.upper(), logging.INFO))
