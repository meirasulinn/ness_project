"""
Product Page - Individual Product Details
Handles product page interactions including variants selection and add to cart
"""
import random
from typing import Optional, List, Dict
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page


class ProductPage(BasePage):
    """
    eBay Product Page Object
    Manages product details, variant selection, and cart operations
    """
    
    # Locators
    PRODUCT_TITLE = "h1.x-item-title__mainTitle"
    PRODUCT_PRICE = "div.x-price-primary span.ux-textspans"
    
    # Add to Cart
    ADD_TO_CART_BUTTON = "a:has-text('Add to cart'), a:has-text('Add to Cart')"
    ALT_ADD_TO_CART = "a[data-testid='ux-call-to-action']"
    BUY_IT_NOW_BUTTON = "a:has-text('Buy It Now')"
    
    # Variants (Size, Color, Quantity)
    SIZE_DROPDOWN = "select[aria-label*='Size'], select[aria-label*='Select']"
    COLOR_DROPDOWN = "select[aria-label*='Color']"
    QUANTITY_INPUT = "input[aria-label*='Quantity']"
    QUANTITY_DROPDOWN = "select[aria-label*='Quantity']"
    
    # Radio button variants
    VARIANT_BUTTONS = "div[data-testid='x-msku__box']"
    
    # Confirmation
    ADDED_TO_CART_MESSAGE = "div:has-text('added to your cart'), div:has-text('Added to cart')"
    CONTINUE_SHOPPING = "a:has-text('Continue shopping'), button:has-text('Continue shopping')"
    GO_TO_CART = "a:has-text('Go to cart'), a:has-text('View cart')"
    
    # Error messages
    OUT_OF_STOCK = "span:has-text('Out of stock'), div:has-text('This item is no longer available')"
    QUANTITY_ERROR = "div[class*='error']"
    
    def __init__(self, page: Page):
        """
        Initialize Product Page
        
        Args:
            page: Playwright Page instance
        """
        super().__init__(page)
    
    @screenshot_on_failure
    def navigate_to_product(self, url: str) -> None:
        """
        Navigate to product page
        
        Args:
            url: Product URL
        """
        self.logger.info(f"Navigating to product: {url}")
        self.navigate_to(url)
        self.wait_for_element(self.PRODUCT_TITLE, timeout=15000)
    
    def get_product_title(self) -> str:
        """
        Get product title
        
        Returns:
            Product title
        """
        try:
            return self.get_text(self.PRODUCT_TITLE)
        except:
            return "Unknown Product"
    
    def get_product_price(self) -> Optional[float]:
        """
        Get product price
        
        Returns:
            Product price or None
        """
        try:
            price_text = self.get_text(self.PRODUCT_PRICE)
            # Extract numeric value
            import re
            clean_text = re.sub(r'[^\d.]', '', price_text.replace(',', ''))
            match = re.search(r'\d+\.?\d*', clean_text)
            if match:
                return float(match.group())
            return None
        except:
            return None
    
    def is_out_of_stock(self) -> bool:
        """
        Check if product is out of stock
        
        Returns:
            True if out of stock, False otherwise
        """
        return self.is_visible(self.OUT_OF_STOCK, timeout=3000)
    
    def has_size_variants(self) -> bool:
        """
        Check if product has size variants
        
        Returns:
            True if size selection available
        """
        return self.is_visible(self.SIZE_DROPDOWN, timeout=3000)
    
    def has_color_variants(self) -> bool:
        """
        Check if product has color variants
        
        Returns:
            True if color selection available
        """
        return self.is_visible(self.COLOR_DROPDOWN, timeout=3000)
    
    def get_available_sizes(self) -> List[str]:
        """
        Get list of available sizes
        
        Returns:
            List of size options
        """
        try:
            if not self.has_size_variants():
                return []
            
            dropdown = self.page.locator(self.SIZE_DROPDOWN).first
            options = dropdown.locator("option").all()
            
            sizes = []
            for option in options:
                value = option.get_attribute("value")
                text = option.text_content()
                if value and value not in ["-1", "0", ""] and text:
                    sizes.append(value)
            
            return sizes
        except:
            return []
    
    def get_available_colors(self) -> List[str]:
        """
        Get list of available colors
        
        Returns:
            List of color options
        """
        try:
            if not self.has_color_variants():
                return []
            
            dropdown = self.page.locator(self.COLOR_DROPDOWN).first
            options = dropdown.locator("option").all()
            
            colors = []
            for option in options:
                value = option.get_attribute("value")
                text = option.text_content()
                if value and value not in ["-1", "0", ""] and text:
                    colors.append(value)
            
            return colors
        except:
            return []
    
    @screenshot_on_failure
    def select_random_size(self) -> bool:
        """
        Select random available size
        
        Returns:
            True if size selected, False otherwise
        """
        try:
            sizes = self.get_available_sizes()
            if not sizes:
                self.logger.info("No size variants available")
                return False
            
            selected_size = random.choice(sizes)
            self.logger.info(f"Selecting random size: {selected_size}")
            
            self.select_dropdown(self.SIZE_DROPDOWN, selected_size)
            self.wait(1000)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to select size: {str(e)}")
            return False
    
    @screenshot_on_failure
    def select_random_color(self) -> bool:
        """
        Select random available color
        
        Returns:
            True if color selected, False otherwise
        """
        try:
            colors = self.get_available_colors()
            if not colors:
                self.logger.info("No color variants available")
                return False
            
            selected_color = random.choice(colors)
            self.logger.info(f"Selecting random color: {selected_color}")
            
            self.select_dropdown(self.COLOR_DROPDOWN, selected_color)
            self.wait(1000)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to select color: {str(e)}")
            return False
    
    @screenshot_on_failure
    def set_quantity(self, quantity: int = 1) -> bool:
        """
        Set product quantity
        
        Args:
            quantity: Desired quantity
            
        Returns:
            True if quantity set successfully
        """
        try:
            # Try quantity input field
            if self.is_visible(self.QUANTITY_INPUT, timeout=2000):
                self.fill(self.QUANTITY_INPUT, str(quantity))
                return True
            
            # Try quantity dropdown
            if self.is_visible(self.QUANTITY_DROPDOWN, timeout=2000):
                self.select_dropdown(self.QUANTITY_DROPDOWN, str(quantity))
                return True
            
            self.logger.info("No quantity selector found, using default")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to set quantity: {str(e)}")
            return False
    
    @screenshot_on_failure
    def click_add_to_cart(self) -> bool:
        """
        Click Add to Cart button
        
        Returns:
            True if clicked successfully, False otherwise
        """
        try:
            self.logger.info("Clicking Add to Cart button")
            
            # Try primary selector
            if self.is_visible(self.ADD_TO_CART_BUTTON, timeout=5000):
                self.click(self.ADD_TO_CART_BUTTON)
            elif self.is_visible(self.ALT_ADD_TO_CART, timeout=5000):
                self.click(self.ALT_ADD_TO_CART)
            else:
                self.logger.warning("Add to Cart button not found")
                return False
            
            # Wait for confirmation
            self.wait(2000)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to click Add to Cart: {str(e)}")
            return False
    
    def is_added_to_cart(self) -> bool:
        """
        Check if item was successfully added to cart
        
        Returns:
            True if added successfully
        """
        return self.is_visible(self.ADDED_TO_CART_MESSAGE, timeout=5000)
    
    @screenshot_on_failure
    def add_to_cart_with_variants(self, quantity: int = 1) -> bool:
        """
        Complete add to cart flow with automatic variant selection
        
        Args:
            quantity: Desired quantity
            
        Returns:
            True if successfully added, False otherwise
        """
        try:
            product_title = self.get_product_title()
            self.logger.info(f"Adding product to cart: {product_title}")
            
            # Check if out of stock
            if self.is_out_of_stock():
                self.logger.warning("Product is out of stock")
                return False
            
            # Select variants if available
            if self.has_size_variants():
                if not self.select_random_size():
                    self.logger.warning("Failed to select size")
            
            if self.has_color_variants():
                if not self.select_random_color():
                    self.logger.warning("Failed to select color")
            
            # Set quantity
            self.set_quantity(quantity)
            
            # Take screenshot before adding
            self.take_screenshot(f"before_add_to_cart")
            
            # Click add to cart
            if not self.click_add_to_cart():
                return False
            
            # Verify added
            if self.is_added_to_cart():
                self.logger.info(f"Successfully added {product_title} to cart")
                self.take_screenshot(f"added_to_cart_success")
                
                # Click continue shopping if available
                if self.is_visible(self.CONTINUE_SHOPPING, timeout=3000):
                    self.click(self.CONTINUE_SHOPPING)
                    self.wait(1000)
                
                return True
            else:
                self.logger.warning("Could not verify item was added to cart")
                self.take_screenshot(f"add_to_cart_uncertain")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to add product to cart: {str(e)}")
            self.take_screenshot(f"add_to_cart_failed")
            return False
