"""
Login Page - eBay Login/Authentication
Handles user authentication and sign-in flows
"""
from typing import Optional
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page


class LoginPage(BasePage):
    """
    eBay Login Page Object
    Manages authentication and user sign-in
    """
    
    # Locators - Following Page Object Model pattern
    SIGN_IN_LINK = "a:has-text('Sign in')"
    EMAIL_INPUT = "input[id='userid']"
    PASSWORD_INPUT = "input[id='pass']"
    CONTINUE_BUTTON = "button[id='signin-continue-btn']"
    SIGN_IN_BUTTON = "button[id='sgnBt']"
    ERROR_MESSAGE = "div[class*='errMsg']"
    ACCOUNT_MENU = "button[id='gh-ug']"
    
    # Alternative selectors for robustness
    ALT_SIGN_IN_LINK = "#gh-ug a"
    ALT_EMAIL_INPUT = "#userid"
    ALT_PASSWORD_INPUT = "#pass"
    
    def __init__(self, page: Page):
        """
        Initialize Login Page
        
        Args:
            page: Playwright Page instance
        """
        super().__init__(page)
        self.url = f"{self.config.base_url}/signin"
    
    @screenshot_on_failure
    def navigate_to_login(self) -> None:
        """Navigate to eBay login page"""
        self.logger.info("Navigating to login page")
        self.navigate_to(self.url)
        

    
    @screenshot_on_failure
    def click_sign_in(self) -> None:
        """Click sign-in link from homepage"""
        self.logger.info("Clicking sign-in link")
        
        try:
            self.click(self.SIGN_IN_LINK)
        except:
            # Try alternative selector
            self.click(self.ALT_SIGN_IN_LINK)
    
    @screenshot_on_failure
    def enter_email(self, email: str) -> None:
        """
        Enter email address
        
        Args:
            email: User email address
        """
        self.logger.info(f"Entering email: {email}")
        
        try:
            self.wait_for_element(self.EMAIL_INPUT)
            self.fill(self.EMAIL_INPUT, email)
        except:
            # Try alternative selector
            self.fill(self.ALT_EMAIL_INPUT, email)
    
    @screenshot_on_failure
    def click_continue(self) -> None:
        """Click continue button after entering email"""
        self.logger.info("Clicking continue button")
        self.click(self.CONTINUE_BUTTON)
        self.wait(1000)  # Wait for page transition
    
    @screenshot_on_failure
    def enter_password(self, password: str) -> None:
        """
        Enter password
        
        Args:
            password: User password
        """
        self.logger.info("Entering password")
        
        try:
            self.wait_for_element(self.PASSWORD_INPUT)
            self.fill(self.PASSWORD_INPUT, password)
        except:
            # Try alternative selector
            self.fill(self.ALT_PASSWORD_INPUT, password)
    
    @screenshot_on_failure
    def click_sign_in_button(self) -> None:
        """Click final sign-in button"""
        self.logger.info("Clicking sign-in button")
        self.click(self.SIGN_IN_BUTTON)
        self.wait(2000)  # Wait for login to complete
    
    @screenshot_on_failure
    def login(self, email: str, password: str) -> bool:
        """
        Complete login flow
        
        Args:
            email: User email address
            password: User password
            
        Returns:
            True if login successful, False otherwise
        """
        try:
            self.logger.info(f"Attempting to login as: {email}")
            
            # Navigate to login page
            self.navigate_to_login()
            
            # Enter email
            self.enter_email(email)
            
            # Click continue (eBay uses two-step login)
            self.click_continue()
            

            
            # Enter password
            self.enter_password(password)
            
            # Click sign in
            self.click_sign_in_button()
            

            
            # Verify login success
            if self.is_logged_in():
                self.logger.info("Login successful")
                self.take_screenshot("login_success")
                return True
            else:
                self.logger.error("Login failed")
                self.take_screenshot("login_failed")
                return False
                
        except Exception as e:
            self.logger.error(f"Login failed with exception: {str(e)}")
            self.take_screenshot("login_exception")
            return False
    
    def is_logged_in(self) -> bool:
        """
        Check if user is logged in
        
        Returns:
            True if logged in, False otherwise
        """
        # Check for account menu or user-specific elements
        logged_in = self.is_visible(self.ACCOUNT_MENU, timeout=5000)
        
        if logged_in:
            self.logger.info("User is logged in")
        else:
            self.logger.warning("User is not logged in")
        
        return logged_in
    
    def get_error_message(self) -> Optional[str]:
        """
        Get login error message if present
        
        Returns:
            Error message or None
        """
        if self.is_visible(self.ERROR_MESSAGE, timeout=3000):
            return self.get_text(self.ERROR_MESSAGE)
        return None
    
    @screenshot_on_failure
    def logout(self) -> None:
        """Logout from eBay"""
        self.logger.info("Logging out")
        
        try:
            # Click account menu
            self.click(self.ACCOUNT_MENU)
            self.wait(1000)
            
            # Click sign out
            self.click("a:has-text('Sign out')")
            self.wait(2000)
            
            self.logger.info("Logout successful")
            
        except Exception as e:
            self.logger.error(f"Logout failed: {str(e)}")
