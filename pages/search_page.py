"""
Search Page - eBay Search and Filtering
Handles product search, filtering, and result extraction
"""
import re
from typing import List, Dict, Optional
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page, Locator


class SearchPage(BasePage):
    """
    eBay Search Page Object
    Manages search operations, price filtering, and pagination
    """
    
    # Locators
    SEARCH_BOX = "input[id='gh-ac']"
    SEARCH_BUTTON = "input[type='submit'][value='Search']"  # More flexible selector
    
    # Results
    SEARCH_RESULTS = "li.s-item:not(.srp-carousel-list__item--large-items)"  # Product results only, exclude filters
    ITEM_TITLE = "div.s-item__title, h3.s-item__title, span.s-item__title"
    ITEM_PRICE = "span.s-item__price, div.s-item__price"
    ITEM_LINK = "a.s-item__link, a[class*='s-item__link']"
    
    # Price Filter
    MIN_PRICE_INPUT = "input[aria-label*='Minimum Value']"
    MAX_PRICE_INPUT = "input[aria-label*='Maximum Value']"
    PRICE_SUBMIT_BUTTON = "button[aria-label='Submit price range']"
    
    # Alternative price filter selectors
    ALT_MIN_PRICE = "input[name='_udlo']"
    ALT_MAX_PRICE = "input[name='_udhi']"
    ALT_PRICE_SUBMIT = "button.x-price-textbox__submit"
    
    # Pagination
    NEXT_PAGE_BUTTON = "a.pagination__next"
    ALT_NEXT_BUTTON = "nav.pagination a[aria-label='Next']"
    PAGINATION_CURRENT = "nav.pagination span.pagination__selected"
    
    # No results
    NO_RESULTS = "h3.srp-save-null-search__heading"
    
    def __init__(self, page: Page):
        """
        Initialize Search Page
        
        Args:
            page: Playwright Page instance
        """
        super().__init__(page)
        self.base_search_url = f"{self.config.base_url}/sch/i.html"
    
    @screenshot_on_failure
    def search_item(self, query: str) -> None:
        """
        Perform search for items
        
        Args:
            query: Search query string
        """
        self.logger.info(f"Searching for: {query}")
        
        # Navigate to home if not already there
        if self.config.base_url not in self.get_current_url():
            self.navigate_to(self.config.base_url)
        
        # Enter search query
        self.wait_for_element(self.SEARCH_BOX)
        self.fill(self.SEARCH_BOX, query)
        
        # Press Enter instead of clicking button (more reliable)
        self.page.keyboard.press('Enter')
        
        # Wait for results to load
        self.wait_for_element(self.SEARCH_RESULTS, timeout=10000)
        self.take_screenshot(f"search_results_{query.replace(' ', '_')}")
    
    @screenshot_on_failure
    def apply_price_filter(self, min_price: Optional[float] = None, max_price: Optional[float] = None) -> bool:
        """
        Apply price range filter
        
        Args:
            min_price: Minimum price (optional)
            max_price: Maximum price (optional)
            
        Returns:
            True if filter applied successfully, False otherwise
        """
        try:
            self.logger.info(f"Applying price filter: min={min_price}, max={max_price}")
            
            # Try primary selectors first
            if self.is_visible(self.MAX_PRICE_INPUT, timeout=5000):
                if min_price:
                    self.fill(self.MIN_PRICE_INPUT, str(min_price))
                if max_price:
                    self.fill(self.MAX_PRICE_INPUT, str(max_price))
                
                self.click(self.PRICE_SUBMIT_BUTTON)
            
            # Try alternative selectors
            elif self.is_visible(self.ALT_MAX_PRICE, timeout=5000):
                if min_price:
                    self.fill(self.ALT_MIN_PRICE, str(min_price))
                if max_price:
                    self.fill(self.ALT_MAX_PRICE, str(max_price))
                
                self.click(self.ALT_PRICE_SUBMIT)
            
            else:
                self.logger.warning("Price filter inputs not found")
                return False
            
            # Wait for results to refresh
            self.wait(2000)
            self.wait_for_element(self.SEARCH_RESULTS, timeout=10000)
            
            self.logger.info("Price filter applied successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to apply price filter: {str(e)}")
            return False
    
    def extract_price(self, price_text: str) -> Optional[float]:
        """
        Extract numeric price from text
        
        Args:
            price_text: Price text (e.g., "$220.00", "$100 to $200")
            
        Returns:
            Numeric price or None if not found
        """
        try:
            # Remove currency symbols and commas
            clean_text = re.sub(r'[^\d.]', '', price_text.replace(',', ''))
            
            # Extract first number (handles ranges like "$100 to $200")
            match = re.search(r'\d+\.?\d*', clean_text)
            if match:
                return float(match.group())
            
            return None
        except:
            return None
    
    def get_search_results(self, max_results: int = 50) -> List[Dict[str, any]]:
        """
        Extract search results with details
        
        Args:
            max_results: Maximum number of results to extract
            
        Returns:
            List of dictionaries containing item details
        """
        results = []
        
        try:
            # Get all result items
            items = self.page.locator(self.SEARCH_RESULTS).all()
            
            for i, item in enumerate(items[:max_results]):
                try:
                    # Extract title
                    title_elem = item.locator(self.ITEM_TITLE)
                    title = title_elem.text_content() if title_elem.count() > 0 else "N/A"
                    
                    # Extract price
                    price_elem = item.locator(self.ITEM_PRICE)
                    price_text = price_elem.text_content() if price_elem.count() > 0 else "$0"
                    price = self.extract_price(price_text)
                    
                    # Extract link
                    link_elem = item.locator(self.ITEM_LINK)
                    link = link_elem.get_attribute('href') if link_elem.count() > 0 else ""
                    
                    # Skip sponsored or invalid items
                    if title == "N/A" or not link or "Shop on eBay" in title:
                        continue
                    
                    results.append({
                        'title': title,
                        'price': price,
                        'price_text': price_text,
                        'url': link,
                        'index': i
                    })
                    
                except Exception as e:
                    self.logger.debug(f"Failed to extract item {i}: {str(e)}")
                    continue
            
            self.logger.info(f"Extracted {len(results)} search results")
            return results
            
        except Exception as e:
            self.logger.error(f"Failed to get search results: {str(e)}")
            return []
    
    def filter_items_by_price(
        self,
        items: List[Dict[str, any]],
        max_price: float
    ) -> List[Dict[str, any]]:
        """
        Filter items by maximum price
        
        Args:
            items: List of item dictionaries
            max_price: Maximum price threshold
            
        Returns:
            Filtered list of items
        """
        filtered = [
            item for item in items
            if item.get('price') is not None and item['price'] <= max_price
        ]
        
        self.logger.info(f"Filtered {len(filtered)} items under ${max_price}")
        return filtered
    
    def has_next_page(self) -> bool:
        """
        Check if next page exists
        
        Returns:
            True if next page available, False otherwise
        """
        try:
            # Try primary selector
            if self.is_visible(self.NEXT_PAGE_BUTTON, timeout=2000):
                return True
            
            # Try alternative selector
            if self.is_visible(self.ALT_NEXT_BUTTON, timeout=2000):
                return True
            
            return False
            
        except:
            return False
    
    @screenshot_on_failure
    def go_to_next_page(self) -> bool:
        """
        Navigate to next page of results
        
        Returns:
            True if navigation successful, False otherwise
        """
        try:
            if not self.has_next_page():
                self.logger.info("No next page available")
                return False
            
            self.logger.info("Navigating to next page")
            
            # Try primary selector
            if self.is_visible(self.NEXT_PAGE_BUTTON, timeout=2000):
                self.click(self.NEXT_PAGE_BUTTON)
            else:
                self.click(self.ALT_NEXT_BUTTON)
            
            # Wait for page to load
            self.wait(2000)
            self.wait_for_element(self.SEARCH_RESULTS, timeout=10000)
            
            self.logger.info("Successfully navigated to next page")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to navigate to next page: {str(e)}")
            return False
    
    def get_current_page_number(self) -> int:
        """
        Get current page number
        
        Returns:
            Current page number (1-based)
        """
        try:
            if self.is_visible(self.PAGINATION_CURRENT, timeout=2000):
                page_text = self.get_text(self.PAGINATION_CURRENT)
                return int(page_text)
            return 1
        except:
            return 1
    
    def has_results(self) -> bool:
        """
        Check if search returned results
        
        Returns:
            True if results found, False otherwise
        """
        # Check for "no results" message
        if self.is_visible(self.NO_RESULTS, timeout=3000):
            self.logger.warning("No search results found")
            return False
        
        # Check for result items
        return self.is_visible(self.SEARCH_RESULTS, timeout=5000)
