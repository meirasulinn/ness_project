"""
Screenshot Helper - Manages Screenshot Capture and Storage
Implements Single Responsibility Principle
"""
import os
from pathlib import Path
from datetime import datetime
from typing import Optional
from playwright.sync_api import Page
from utils.logger_config import LoggerConfig


class ScreenshotHelper:
    """
    Screenshot management utility
    Handles screenshot capture, naming, and storage
    """
    
    def __init__(self, base_path: str = "screenshots"):
        """
        Initialize Screenshot Helper
        
        Args:
            base_path: Base directory for storing screenshots
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.logger = LoggerConfig.get_logger(__name__)
    
    def capture(
        self,
        page: Page,
        name: str,
        subfolder: Optional[str] = None,
        full_page: bool = True
    ) -> str:
        """
        Capture screenshot with automatic naming
        
        Args:
            page: Playwright Page object
            name: Screenshot name/description
            subfolder: Optional subfolder for organization
            full_page: Whether to capture full page or viewport only
            
        Returns:
            Path to saved screenshot
        """
        try:
            # Create timestamp for unique naming
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.png"
            
            # Determine save path
            if subfolder:
                save_dir = self.base_path / subfolder
                save_dir.mkdir(parents=True, exist_ok=True)
            else:
                save_dir = self.base_path
            
            screenshot_path = save_dir / filename
            
            # Capture screenshot
            page.screenshot(path=str(screenshot_path), full_page=full_page)
            
            self.logger.info(f"Screenshot saved: {screenshot_path}")
            return str(screenshot_path)
            
        except Exception as e:
            self.logger.error(f"Failed to capture screenshot: {str(e)}")
            return ""
    
    def capture_element(
        self,
        page: Page,
        selector: str,
        name: str,
        subfolder: Optional[str] = None
    ) -> str:
        """
        Capture screenshot of specific element
        
        Args:
            page: Playwright Page object
            selector: Element selector
            name: Screenshot name
            subfolder: Optional subfolder
            
        Returns:
            Path to saved screenshot
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.png"
            
            if subfolder:
                save_dir = self.base_path / subfolder
                save_dir.mkdir(parents=True, exist_ok=True)
            else:
                save_dir = self.base_path
            
            screenshot_path = save_dir / filename
            
            element = page.locator(selector).first
            element.screenshot(path=str(screenshot_path))
            
            self.logger.info(f"Element screenshot saved: {screenshot_path}")
            return str(screenshot_path)
            
        except Exception as e:
            self.logger.error(f"Failed to capture element screenshot: {str(e)}")
            return ""
    
    def cleanup_old_screenshots(self, days: int = 7) -> None:
        """
        Delete screenshots older than specified days
        
        Args:
            days: Number of days to retain screenshots
        """
        try:
            cutoff_time = datetime.now().timestamp() - (days * 86400)
            
            for file_path in self.base_path.rglob("*.png"):
                if file_path.stat().st_mtime < cutoff_time:
                    file_path.unlink()
                    self.logger.debug(f"Deleted old screenshot: {file_path}")
            
            self.logger.info(f"Cleaned up screenshots older than {days} days")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup screenshots: {str(e)}")
