
import re
from typing import List, Dict, Optional
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page, Locator

class SearchPage(BasePage):
    
    
    SEARCH_BOX = "input[id='gh-ac']"
    SEARCH_BUTTON = "input[id='gh-search-btn']"
    
    SEARCH_RESULTS = "#srp-river-results > ul > li.s-card"  # Individual card items
    ITEM_TITLE = ".s-card__title span.su-styled-text"  # Title text
    ITEM_PRICE = "span.s-card__price"  # Price span
    ITEM_LINK = "a.s-card__link"  # Card link
    
    MIN_PRICE_INPUT = "input[aria-label*='Minimum Value']"
    MAX_PRICE_INPUT = "input[aria-label*='Maximum Value']"
    PRICE_SUBMIT_BUTTON = "button[aria-label='Submit price range']"
    
    ALT_MIN_PRICE = "input[name='_udlo']"
    ALT_MAX_PRICE = "input[name='_udhi']"
    ALT_PRICE_SUBMIT = "button.x-price-textbox__submit"
    
    NEXT_PAGE_BUTTON = "a.pagination__next"
    ALT_NEXT_BUTTON = "nav.pagination a[aria-label='Next']"
    PAGINATION_CURRENT = "nav.pagination span.pagination__selected"
    
    NO_RESULTS = "h3.srp-save-null-search__heading"
    
    def __init__(self, page: Page):
        
        super().__init__(page)
        self.base_search_url = f"{self.config.base_url}/sch/i.html"
    
    @screenshot_on_failure
    def search_item(self, query: str) -> None:
        
        self.logger.info(f"Searching for: {query}")
        
        if self.config.base_url not in self.get_current_url():
            self.navigate_to(self.config.base_url)
        
        self.wait_for_element(self.SEARCH_BOX)
        search_box = self.page.locator(self.SEARCH_BOX)
        search_box.fill(query)
        search_box.press('Enter')  # Press Enter directly from the element
        
        try:
            self.page.wait_for_url('**/sch/i.html**', timeout=10000)
        except:
            self.logger.warning("URL did not change to search results page")
        
        self.page.wait_for_load_state('domcontentloaded', timeout=10000)
        self.wait(2000)
        
        current_url = self.get_current_url()
        self.logger.info(f"Current URL after search: {current_url}")
        
        all_li = self.page.locator("li").count()
        self.logger.info(f"Total <li> elements on page: {all_li}")
        
        try:
            results_count = self.page.locator("li.s-item").count()
            self.logger.info(f"Found li.s-item elements: {results_count}")
        except:
            self.logger.warning("Could not count li.s-item elements")
        
        self.wait_for_element("#srp-river-results > ul", timeout=10000)
        self.take_screenshot(f"search_results_{query.replace(' ', '_')}")
    
    @screenshot_on_failure
    def apply_price_filter(self, min_price: Optional[float] = None, max_price: Optional[float] = None) -> bool:
        
        try:
            self.logger.info(f"Applying price filter: min={min_price}, max={max_price}")
            
            if self.is_visible(self.MAX_PRICE_INPUT, timeout=5000):
                if min_price:
                    self.click(self.MIN_PRICE_INPUT)
                    self.fill(self.MIN_PRICE_INPUT, str(int(min_price)))
                if max_price:
                    self.click(self.MAX_PRICE_INPUT)
                    self.fill(self.MAX_PRICE_INPUT, str(int(max_price)))
                    self.page.keyboard.press('Enter')  # Press Enter to trigger validation
                
                self.wait(1500)
                self.click(self.PRICE_SUBMIT_BUTTON)
            
            elif self.is_visible(self.ALT_MAX_PRICE, timeout=5000):
                if min_price:
                    self.fill(self.ALT_MIN_PRICE, str(int(min_price)))
                if max_price:
                    self.fill(self.ALT_MAX_PRICE, str(int(max_price)))
                
                self.wait(1000)
                self.click(self.ALT_PRICE_SUBMIT)
            
            else:
                self.logger.warning("Price filter inputs not found")
                return False
            
            self.wait(2000)
            self.wait_for_element("#srp-river-results > ul", timeout=10000)
            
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
            clean_text = re.sub(r'[^\d.]', '', price_text.replace(',', ''))
            
            match = re.search(r'\d+\.?\d*', clean_text)
            if match:
                return float(match.group())
            
            return None
        except:
            return None
    
    def get_search_results(self, max_results: int = 50) -> List[Dict[str, any]]:
        
        results = []
        
        try:
            items = self.page.locator(self.SEARCH_RESULTS).all()
            
            for i, item in enumerate(items[:max_results]):
                try:
                    title_elem = item.locator(self.ITEM_TITLE).first
                    title = title_elem.text_content() if title_elem.count() > 0 else "N/A"
                    
                    price_elem = item.locator(self.ITEM_PRICE).first
                    price_text = price_elem.text_content() if price_elem.count() > 0 else "$0"
                    price = self.extract_price(price_text)
                    
                    link_elem = item.locator(self.ITEM_LINK).first
                    link = link_elem.get_attribute('href') if link_elem.count() > 0 else ""
                    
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
        
        filtered = [
            item for item in items
            if item.get('price') is not None and item['price'] <= max_price
        ]
        
        self.logger.info(f"Filtered {len(filtered)} items under ${max_price}")
        return filtered
    
    def has_next_page(self) -> bool:
        
        try:
            if self.is_visible(self.NEXT_PAGE_BUTTON, timeout=2000):
                return True
            
            if self.is_visible(self.ALT_NEXT_BUTTON, timeout=2000):
                return True
            
            return False
            
        except:
            return False
    
    @screenshot_on_failure
    def go_to_next_page(self) -> bool:
        
        try:
            if not self.has_next_page():
                self.logger.info("No next page available")
                return False
            
            self.logger.info("Navigating to next page")
            
            if self.is_visible(self.NEXT_PAGE_BUTTON, timeout=2000):
                self.click(self.NEXT_PAGE_BUTTON)
            else:
                self.click(self.ALT_NEXT_BUTTON)
            
            self.wait(2000)
            self.wait_for_element("#srp-river-results > ul", timeout=10000)
            
            self.logger.info("Successfully navigated to next page")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to navigate to next page: {str(e)}")
            return False
    
    def get_current_page_number(self) -> int:
        
        try:
            if self.is_visible(self.PAGINATION_CURRENT, timeout=2000):
                page_text = self.get_text(self.PAGINATION_CURRENT)
                return int(page_text)
            return 1
        except:
            return 1
    
    def has_results(self) -> bool:
        
        if self.is_visible(self.NO_RESULTS, timeout=3000):
            self.logger.warning("No search results found")
            return False
        
        return self.is_visible("#srp-river-results > ul", timeout=5000)
