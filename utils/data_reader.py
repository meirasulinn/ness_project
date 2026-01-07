"""
Data Reader - Strategy Pattern Implementation
Supports multiple data formats (JSON, CSV, YAML)
Demonstrates Open/Closed Principle - open for extension, closed for modification
"""
import json
import csv
import yaml
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List
from utils.logger_config import LoggerConfig


class DataReaderStrategy(ABC):
    """
    Abstract base class for data reading strategies
    Defines interface for all data readers
    """
    
    @abstractmethod
    def read(self, file_path: str) -> Any:
        """
        Read data from file
        
        Args:
            file_path: Path to data file
            
        Returns:
            Parsed data
        """
        pass


class JsonDataReader(DataReaderStrategy):
    """JSON file reader implementation"""
    
    def read(self, file_path: str) -> Dict[str, Any]:
        """
        Read JSON file
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Dictionary containing JSON data
        """
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)


class YamlDataReader(DataReaderStrategy):
    """YAML file reader implementation"""
    
    def read(self, file_path: str) -> Dict[str, Any]:
        """
        Read YAML file
        
        Args:
            file_path: Path to YAML file
            
        Returns:
            Dictionary containing YAML data
        """
        with open(file_path, 'r', encoding='utf-8') as file:
            return yaml.safe_load(file)


class CsvDataReader(DataReaderStrategy):
    """CSV file reader implementation"""
    
    def read(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Read CSV file
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            List of dictionaries containing CSV data
        """
        data = []
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            for row in csv_reader:
                data.append(dict(row))
        return data


class DataReader:
    """
    Context class for data reading
    Uses Strategy Pattern to support multiple file formats
    """
    
    def __init__(self):
        """Initialize DataReader with logger"""
        self.logger = LoggerConfig.get_logger(__name__)
        self._strategies: Dict[str, DataReaderStrategy] = {
            'json': JsonDataReader(),
            'yaml': YamlDataReader(),
            'yml': YamlDataReader(),
            'csv': CsvDataReader()
        }
    
    def read_data(self, file_path: str, file_format: str = None) -> Any:
        """
        Read data from file using appropriate strategy
        
        Args:
            file_path: Path to data file
            file_format: File format (json, yaml, csv). Auto-detected if None
            
        Returns:
            Parsed data
            
        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file doesn't exist
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
        # Auto-detect format from extension if not provided
        if file_format is None:
            file_format = path.suffix.lstrip('.')
        
        file_format = file_format.lower()
        
        if file_format not in self._strategies:
            raise ValueError(
                f"Unsupported file format: {file_format}. "
                f"Supported formats: {list(self._strategies.keys())}"
            )
        
        strategy = self._strategies[file_format]
        
        try:
            self.logger.info(f"Reading data from {file_path} using {file_format} reader")
            data = strategy.read(str(path))
            self.logger.debug(f"Successfully read data from {file_path}")
            return data
        except Exception as e:
            self.logger.error(f"Failed to read data from {file_path}: {str(e)}")
            raise
    
    def read_test_data(self) -> Dict[str, Any]:
        """
        Read test data from default test_data.json file
        
        Returns:
            Test data dictionary
        """
        test_data_path = Path(__file__).parent.parent / "config" / "test_data.json"
        return self.read_data(str(test_data_path), 'json')
    
    def register_strategy(self, file_format: str, strategy: DataReaderStrategy) -> None:
        """
        Register new data reading strategy
        Demonstrates Open/Closed Principle - extending without modifying
        
        Args:
            file_format: File format identifier
            strategy: DataReaderStrategy implementation
        """
        self._strategies[file_format.lower()] = strategy
        self.logger.info(f"Registered new data reader strategy for format: {file_format}")
