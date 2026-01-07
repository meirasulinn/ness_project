from typing import Optional
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page

class LoginPage(BasePage):
    
    SIGN_IN_LINK = "a:has-text('Sign in')"
    EMAIL_INPUT = "input[id='userid']"
    PASSWORD_INPUT = "input[id='pass']"
    CONTINUE_BUTTON = "button[id='signin-continue-btn']"
    SIGN_IN_BUTTON = "button[id='sgnBt']"
    ERROR_MESSAGE = "div[class*='errMsg']"
    ACCOUNT_MENU = "button[id='gh-ug']"
    ALT_SIGN_IN_LINK = "#gh-ug a"
    ALT_EMAIL_INPUT = "#userid"
    ALT_PASSWORD_INPUT = "#pass"
    
    def __init__(self, page: Page):
        super().__init__(page)
        self.url = f"{self.config.base_url}/signin"
    
    @screenshot_on_failure
    def navigate_to_login(self) -> None:
        self.logger.info("Navigating to login page")
        self.navigate_to(self.url)
        
        try:
            if self.is_visible("#gh-logo", timeout=3000):
                self.click("#gh-logo")
                self.wait(1000)
                self.logger.info("Clicked eBay logo to return to homepage")
        except:
            self.logger.debug("Could not click eBay logo, continuing")
        

    
    @screenshot_on_failure
    def click_sign_in(self) -> None:
        
        self.logger.info("Clicking sign-in link")
        
        try:
            self.click(self.SIGN_IN_LINK)
        except:
            self.click(self.ALT_SIGN_IN_LINK)
    
    @screenshot_on_failure
    def enter_email(self, email: str) -> None:
        
        self.logger.info(f"Entering email: {email}")
        
        try:
            self.wait_for_element(self.EMAIL_INPUT)
            self.fill(self.EMAIL_INPUT, email)
        except:
            self.fill(self.ALT_EMAIL_INPUT, email)
    
    @screenshot_on_failure
    def click_continue(self) -> None:
        
        self.logger.info("Clicking continue button")
        self.click(self.CONTINUE_BUTTON)
        self.wait(1000)  # Wait for page transition
    
    @screenshot_on_failure
    def enter_password(self, password: str) -> None:
        
        self.logger.info("Entering password")
        
        try:
            self.wait_for_element(self.PASSWORD_INPUT)
            self.fill(self.PASSWORD_INPUT, password)
        except:
            self.fill(self.ALT_PASSWORD_INPUT, password)
    
    @screenshot_on_failure
    def click_sign_in_button(self) -> None:
        
        self.logger.info("Clicking sign-in button")
        self.click(self.SIGN_IN_BUTTON)
        self.wait(2000)  # Wait for login to complete
    
    @screenshot_on_failure
    def login(self, email: str, password: str) -> bool:
        
        try:
            self.logger.info(f"Attempting to login as: {email}")
            
            self.navigate_to_login()
            
            self.enter_email(email)
            
            self.click_continue()
            

            
            self.enter_password(password)
            
            self.click_sign_in_button()
            

            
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
        
        logged_in = self.is_visible(self.ACCOUNT_MENU, timeout=5000)
        
        if logged_in:
            self.logger.info("User is logged in")
        else:
            self.logger.warning("User is not logged in")
        
        return logged_in
    
    def get_error_message(self) -> Optional[str]:
        
        if self.is_visible(self.ERROR_MESSAGE, timeout=3000):
            return self.get_text(self.ERROR_MESSAGE)
        return None
    
    @screenshot_on_failure
    def logout(self) -> None:
        
        self.logger.info("Logging out")
        
        try:
            self.click(self.ACCOUNT_MENU)
            self.wait(1000)
            
            self.click("a:has-text('Sign out')")
            self.wait(2000)
            
            self.logger.info("Logout successful")
            
        except Exception as e:
            self.logger.error(f"Logout failed: {str(e)}")
