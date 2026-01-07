from typing import Optional, List, Callable
from functools import wraps
import time
from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeout
from utils.config_manager import ConfigManager
from utils.logger_config import LoggerConfig
from utils.screenshot_helper import ScreenshotHelper

def screenshot_on_failure(func: Callable) -> Callable:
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
    
    def __init__(self, page: Page):
        self.page = page
        self.config = ConfigManager()
        self.logger = LoggerConfig.get_logger(self.__class__.__name__)
        self.screenshot_helper = ScreenshotHelper(self.config.screenshot_path)
        self.timeout = self.config.default_timeout
    
    @screenshot_on_failure
    def navigate_to(self, url: str) -> None:
        self.logger.info(f"Navigating to: {url}")
        self.page.goto(url, timeout=self.config.get('timeouts.navigation', 60000))
        self.page.wait_for_load_state('domcontentloaded')
    
    def get_current_url(self) -> str:
        return self.page.url
    
    def get_title(self) -> str:
        return self.page.title()
    
    @screenshot_on_failure
    def click(self, selector: str, timeout: Optional[int] = None) -> None:
        self.logger.debug(f"Clicking element: {selector}")
        locator = self.page.locator(selector)
        locator.click(timeout=timeout or self.timeout)
    
    @screenshot_on_failure
    def fill(self, selector: str, value: str, timeout: Optional[int] = None) -> None:
        self.logger.debug(f"Filling '{selector}' with value: {value}")
        locator = self.page.locator(selector)
        locator.fill(value, timeout=timeout or self.timeout)
    
    @screenshot_on_failure
    def type_text(self, selector: str, text: str, delay: int = 100) -> None:
        self.logger.debug(f"Typing into '{selector}': {text}")
        locator = self.page.locator(selector)
        locator.type(text, delay=delay)
    
    @screenshot_on_failure
    def select_dropdown(self, selector: str, value: str) -> None:
        self.logger.debug(f"Selecting '{value}' from dropdown '{selector}'")
        self.page.locator(selector).select_option(value)
    
    def is_visible(self, selector: str, timeout: int = 5000) -> bool:
        try:
            locator = self.page.locator(selector).first
            locator.wait_for(state='visible', timeout=timeout)
            return True
        except PlaywrightTimeout:
            return False
    
    def is_element_present(self, selector: str) -> bool:
        return self.page.locator(selector).count() > 0
    
    def get_text(self, selector: str, timeout: Optional[int] = None) -> str:
        locator = self.page.locator(selector).first
        return locator.text_content(timeout=timeout or self.timeout) or ""
    
    def get_attribute(self, selector: str, attribute: str) -> Optional[str]:
        locator = self.page.locator(selector).first
        return locator.get_attribute(attribute)
    
    def get_all_elements(self, selector: str) -> List[Locator]:
        return self.page.locator(selector).all()
    
    def wait_for_element(self, selector: str, state: str = 'visible', timeout: Optional[int] = None) -> None:
        self.logger.debug(f"Waiting for element '{selector}' to be {state}")
        locator = self.page.locator(selector)
        locator.wait_for(state=state, timeout=timeout or self.timeout)
    
    def wait_for_url(self, url_pattern: str, timeout: Optional[int] = None) -> None:
        self.logger.debug(f"Waiting for URL pattern: {url_pattern}")
        self.page.wait_for_url(url_pattern, timeout=timeout or self.timeout)
    
    def wait(self, milliseconds: int) -> None:
        time.sleep(milliseconds / 1000)
    
    def scroll_to_element(self, selector: str) -> None:
        self.logger.debug(f"Scrolling to element: {selector}")
        locator = self.page.locator(selector).first
        locator.scroll_into_view_if_needed()
    
    def scroll_to_bottom(self) -> None:
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    
    def take_screenshot(self, name: str, full_page: bool = True) -> str:
        return self.screenshot_helper.capture(
            self.page,
            name,
            subfolder=self.__class__.__name__,
            full_page=full_page
        )
    
    def highlight_element(self, selector: str) -> None:
        self.page.locator(selector).first.highlight()
    
    def execute_script(self, script: str, *args) -> any:
        return self.page.evaluate(script, *args)

