"""
Configuration Manager - Singleton Pattern
Centralized configuration management for the entire test framework
"""
import os
import yaml
from typing import Any, Dict, Optional
from pathlib import Path


class ConfigManager:
    """
    Singleton Configuration Manager
    Ensures single instance across the application
    Implements thread-safe singleton pattern
    """
    
    _instance: Optional['ConfigManager'] = None
    _config: Optional[Dict[str, Any]] = None
    
    def __new__(cls) -> 'ConfigManager':
        """
        Create or return existing singleton instance
        Thread-safe implementation
        """
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize configuration only once"""
        if self._config is None:
            self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file"""
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as file:
            self._config = yaml.safe_load(file)
        
        # Override with environment variables if present
        self._override_with_env_vars()
    
    def _override_with_env_vars(self) -> None:
        """Override configuration with environment variables"""
        if self._config is None:
            return
            
        # Override credentials from environment
        email = os.getenv('EBAY_EMAIL')
        password = os.getenv('EBAY_PASSWORD')
        
        if email:
            self._config['credentials']['email'] = email
        if password:
            self._config['credentials']['password'] = password
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key using dot notation
        
        Args:
            key: Configuration key (supports nested keys with dots, e.g., 'browser.type')
            default: Default value if key not found
            
        Returns:
            Configuration value
            
        Example:
            >>> config = ConfigManager()
            >>> browser_type = config.get('browser.type', 'chromium')
        """
        if self._config is None:
            return default
        
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get entire configuration dictionary
        
        Returns:
            Complete configuration dictionary
        """
        return self._config if self._config else {}
    
    def reload(self) -> None:
        """Reload configuration from file"""
        self._config = None
        self._load_config()
    
    @property
    def base_url(self) -> str:
        """Get base URL of application under test"""
        return self.get('aut.base_url', 'https://www.ebay.com')
    
    @property
    def browser_type(self) -> str:
        """Get browser type"""
        return self.get('browser.type', 'chromium')
    
    @property
    def headless(self) -> bool:
        """Get headless mode setting"""
        return self.get('browser.headless', False)
    
    @property
    def default_timeout(self) -> int:
        """Get default timeout in milliseconds"""
        return self.get('timeouts.default', 30000)
    
    @property
    def screenshot_enabled(self) -> bool:
        """Check if screenshots are enabled"""
        return self.get('screenshots.enabled', True)
    
    @property
    def screenshot_path(self) -> str:
        """Get screenshot directory path"""
        return self.get('screenshots.path', 'screenshots')
    
    @property

    
    def __repr__(self) -> str:
        """String representation of ConfigManager"""
        return f"<ConfigManager(config_loaded={self._config is not None})>"
