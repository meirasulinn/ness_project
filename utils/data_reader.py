
import json
import csv
import yaml
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List
from utils.logger_config import LoggerConfig

class DataReaderStrategy(ABC):
    
    
    @abstractmethod
    def read(self, file_path: str) -> Any:
        
        pass

class JsonDataReader(DataReaderStrategy):
    
    
    def read(self, file_path: str) -> Dict[str, Any]:
        
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)

class YamlDataReader(DataReaderStrategy):
    
    
    def read(self, file_path: str) -> Dict[str, Any]:
        
        with open(file_path, 'r', encoding='utf-8') as file:
            return yaml.safe_load(file)

class CsvDataReader(DataReaderStrategy):
    
    
    def read(self, file_path: str) -> List[Dict[str, Any]]:
        
        data = []
        with open(file_path, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            for row in csv_reader:
                data.append(dict(row))
        return data

class DataReader:
    
    
    def __init__(self):
        
        self.logger = LoggerConfig.get_logger(__name__)
        self._strategies: Dict[str, DataReaderStrategy] = {
            'json': JsonDataReader(),
            'yaml': YamlDataReader(),
            'yml': YamlDataReader(),
            'csv': CsvDataReader()
        }
    
    def read_data(self, file_path: str, file_format: str = None) -> Any:
        
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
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
        
        test_data_path = Path(__file__).parent.parent / "config" / "test_data.json"
        return self.read_data(str(test_data_path), 'json')
    
    def register_strategy(self, file_format: str, strategy: DataReaderStrategy) -> None:
        
        self._strategies[file_format.lower()] = strategy
        self.logger.info(f"Registered new data reader strategy for format: {file_format}")
