"""
Base Page - Foundation for all Page Objects
Implements SOLID principles and common page functionality
Uses Dependency Inversion Principle - depends on abstractions (Page interface)
"""
from typing import Optional, List, Callable
from functools import wraps
import time
from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeout
from utils.config_manager import ConfigManager
from utils.logger_config import LoggerConfig
from utils.screenshot_helper import ScreenshotHelper


def screenshot_on_failure(func: Callable) -> Callable:
    """
    Decorator to capture screenshot on action failure
    Demonstrates Decorator Pattern for cross-cutting concerns
    """
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        try:
            return func(self, *args, **kwargs)
        except Exception as e:
            if self.config.screenshot_enabled:
                screenshot_name = f"failure_{func.__name__}"
                self.screenshot_helper.capture(
                    self.page,
                    screenshot_name,
                    subfolder="failures"
                )
            self.logger.error(f"Action failed in {func.__name__}: {str(e)}")
            raise
    return wrapper


class BasePage:
    """
    Base Page Object
    Provides common functionality for all page objects
    Follows Single Responsibility Principle - handles only page-level operations
    """
    
    def __init__(self, page: Page):
        """
        Initialize Base Page
        
        Args:
            page: Playwright Page instance
        """
        self.page = page
        self.config = ConfigManager()
        self.logger = LoggerConfig.get_logger(self.__class__.__name__)
        self.screenshot_helper = ScreenshotHelper(self.config.screenshot_path)
        self.timeout = self.config.default_timeout
    
    # ==================== Navigation ====================
    
    @screenshot_on_failure
    def navigate_to(self, url: str) -> None:
        """
        Navigate to specified URL
        
        Args:
            url: Target URL
        """
        self.logger.info(f"Navigating to: {url}")
        self.page.goto(url, timeout=self.config.get('timeouts.navigation', 60000))
        self.page.wait_for_load_state('domcontentloaded')
    
    def get_current_url(self) -> str:
        """Get current page URL"""
        return self.page.url
    
    def get_title(self) -> str:
        """Get page title"""
        return self.page.title()
    
    # ==================== Element Interactions ====================
    
    @screenshot_on_failure
    def click(self, selector: str, timeout: Optional[int] = None) -> None:
        """
        Click element with wait
        
        Args:
            selector: Element selector
            timeout: Optional timeout override
        """
        self.logger.debug(f"Clicking element: {selector}")
        locator = self.page.locator(selector)
        locator.click(timeout=timeout or self.timeout)
    
    @screenshot_on_failure
    def fill(self, selector: str, value: str, timeout: Optional[int] = None) -> None:
        """
        Fill input field
        
        Args:
            selector: Element selector
            value: Value to fill
            timeout: Optional timeout override
        """
        self.logger.debug(f"Filling '{selector}' with value: {value}")
        locator = self.page.locator(selector)
        locator.fill(value, timeout=timeout or self.timeout)
    
    @screenshot_on_failure
    def type_text(self, selector: str, text: str, delay: int = 100) -> None:
        """
        Type text with delay (simulates human typing)
        
        Args:
            selector: Element selector
            text: Text to type
            delay: Delay between keystrokes in milliseconds
        """
        self.logger.debug(f"Typing into '{selector}': {text}")
        locator = self.page.locator(selector)
        locator.type(text, delay=delay)
    
    @screenshot_on_failure
    def select_dropdown(self, selector: str, value: str) -> None:
        """
        Select dropdown option
        
        Args:
            selector: Dropdown selector
            value: Value to select
        """
        self.logger.debug(f"Selecting '{value}' from dropdown '{selector}'")
        self.page.locator(selector).select_option(value)
    
    # ==================== Element Queries ====================
    
    def is_visible(self, selector: str, timeout: int = 5000) -> bool:
        """
        Check if element is visible
        
        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
            
        Returns:
            True if visible, False otherwise
        """
        try:
            locator = self.page.locator(selector)
            locator.wait_for(state='visible', timeout=timeout)
            return True
        except PlaywrightTimeout:
            return False
    
    def is_element_present(self, selector: str) -> bool:
        """
        Check if element is present in DOM
        
        Args:
            selector: Element selector
            
        Returns:
            True if present, False otherwise
        """
        return self.page.locator(selector).count() > 0
    
    def get_text(self, selector: str, timeout: Optional[int] = None) -> str:
        """
        Get element text content
        
        Args:
            selector: Element selector
            timeout: Optional timeout override
            
        Returns:
            Element text
        """
        locator = self.page.locator(selector).first
        return locator.text_content(timeout=timeout or self.timeout) or ""
    
    def get_attribute(self, selector: str, attribute: str) -> Optional[str]:
        """
        Get element attribute value
        
        Args:
            selector: Element selector
            attribute: Attribute name
            
        Returns:
            Attribute value or None
        """
        locator = self.page.locator(selector).first
        return locator.get_attribute(attribute)
    
    def get_all_elements(self, selector: str) -> List[Locator]:
        """
        Get all elements matching selector
        
        Args:
            selector: Element selector
            
        Returns:
            List of Locator objects
        """
        return self.page.locator(selector).all()
    
    # ==================== Wait Operations ====================
    
    def wait_for_element(
        self,
        selector: str,
        state: str = 'visible',
        timeout: Optional[int] = None
    ) -> None:
        """
        Wait for element to reach specified state
        
        Args:
            selector: Element selector
            state: Element state ('visible', 'hidden', 'attached', 'detached')
            timeout: Optional timeout override
        """
        self.logger.debug(f"Waiting for element '{selector}' to be {state}")
        locator = self.page.locator(selector)
        locator.wait_for(state=state, timeout=timeout or self.timeout)
    
    def wait_for_url(self, url_pattern: str, timeout: Optional[int] = None) -> None:
        """
        Wait for URL to match pattern
        
        Args:
            url_pattern: URL pattern (can be regex)
            timeout: Optional timeout override
        """
        self.logger.debug(f"Waiting for URL pattern: {url_pattern}")
        self.page.wait_for_url(url_pattern, timeout=timeout or self.timeout)
    
    def wait(self, milliseconds: int) -> None:
        """
        Simple wait/sleep
        
        Args:
            milliseconds: Time to wait in milliseconds
        """
        time.sleep(milliseconds / 1000)
    
    # ==================== Scrolling ====================
    
    def scroll_to_element(self, selector: str) -> None:
        """
        Scroll element into view
        
        Args:
            selector: Element selector
        """
        self.logger.debug(f"Scrolling to element: {selector}")
        locator = self.page.locator(selector).first
        locator.scroll_into_view_if_needed()
    
    def scroll_to_bottom(self) -> None:
        """Scroll to bottom of page"""
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    
    # ==================== Screenshot & Debugging ====================
    
    def take_screenshot(self, name: str, full_page: bool = True) -> str:
        """
        Take screenshot of current page
        
        Args:
            name: Screenshot name
            full_page: Whether to capture full page
            
        Returns:
            Path to screenshot
        """
        return self.screenshot_helper.capture(
            self.page,
            name,
            subfolder=self.__class__.__name__,
            full_page=full_page
        )
    
    def highlight_element(self, selector: str) -> None:
        """
        Highlight element for debugging
        
        Args:
            selector: Element selector
        """
        self.page.locator(selector).first.highlight()
    
    # ==================== JavaScript Execution ====================
    
    def execute_script(self, script: str, *args) -> any:
        """
        Execute JavaScript code
        
        Args:
            script: JavaScript code
            *args: Arguments to pass to script
            
        Returns:
            Script return value
        """
        return self.page.evaluate(script, *args)

