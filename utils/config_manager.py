
import os
import yaml
from typing import Any, Dict, Optional
from pathlib import Path

class ConfigManager:
    
    
    _instance: Optional['ConfigManager'] = None
    _config: Optional[Dict[str, Any]] = None
    
    def __new__(cls) -> 'ConfigManager':
        
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        
        if self._config is None:
            self._load_config()
    
    def _load_config(self) -> None:
        
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as file:
            self._config = yaml.safe_load(file)
        
        self._override_with_env_vars()
    
    def _override_with_env_vars(self) -> None:
        
        if self._config is None:
            return
            
        email = os.getenv('EBAY_EMAIL')
        password = os.getenv('EBAY_PASSWORD')
        
        if email:
            self._config['credentials']['email'] = email
        if password:
            self._config['credentials']['password'] = password
    
    def get(self, key: str, default: Any = None) -> Any:
        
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
        
        return self._config if self._config else {}
    
    def reload(self) -> None:
        
        self._config = None
        self._load_config()
    
    @property
    def base_url(self) -> str:
        
        return self.get('aut.base_url', 'https://www.ebay.com')
    
    @property
    def browser_type(self) -> str:
        
        return self.get('browser.type', 'chromium')
    
    @property
    def headless(self) -> bool:
        
        return self.get('browser.headless', False)
    
    @property
    def default_timeout(self) -> int:
        
        return self.get('timeouts.default', 30000)
    
    @property
    def screenshot_enabled(self) -> bool:
        
        return self.get('screenshots.enabled', True)
    
    @property
    def screenshot_path(self) -> str:
        
        return self.get('screenshots.path', 'screenshots')
    
    @property

    
    def __repr__(self) -> str:
        
        return f"<ConfigManager(config_loaded={self._config is not None})>"
