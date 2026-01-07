
import re
from typing import List, Dict, Optional
from pages.base_page import BasePage, screenshot_on_failure
from playwright.sync_api import Page

class CartPage(BasePage):
    
    
    CART_ICON = "#gh > nav > div.gh-nav__right-wrap > div.gh-cart > div > a"  # Use more specific selector
    CART_BUTTON = "#gh > nav > div.gh-nav__right-wrap > div.gh-cart > div > a > span"
    
    CART_ITEMS = "#mainContent > div > div.columns > div.left-column > div.app-cart > div > ul > li"
    ITEM_TITLE = "div.item-title, h3.item__title"
    ITEM_PRICE = "span.item-price, div.item__price"
    ITEM_QUANTITY = "input[aria-label*='quantity'], select[aria-label*='Quantity']"
    REMOVE_ITEM = "div.foot-action-link button, button[data-test-id='cart-remove-item']"  # Simplified for first match
    
    SUBTOTAL = "div[data-test-id='SUBTOTAL'] span, td:has-text('Subtotal') + td"
    CART_TOTAL = "div[data-test-id='TOTAL'] span, div.cart-summary-line-desc:has-text('Total') + div"
    
    ALT_SUBTOTAL = "span.font-title-3"
    ALT_TOTAL = "div.cart__summary div:has-text('$')"
    
    EMPTY_CART_MESSAGE = "div:has-text('You don\\'t have any items'), h1:has-text('Your shopping cart is empty')"
    
    CHECKOUT_BUTTON = "button:has-text('Go to checkout'), button[data-test-id='cta-top']"
    
    def __init__(self, page: Page):
        
        super().__init__(page)
        self.cart_url = f"{self.config.base_url}/sh/sc/"
    
    @screenshot_on_failure
    def navigate_to_cart(self) -> None:
        
        self.logger.info("Navigating to shopping cart")
        
        try:
            self.wait(3000)
            
            if self.is_visible(self.CART_ICON, timeout=5000):
                self.click(self.CART_ICON)
            elif self.is_visible(self.CART_BUTTON, timeout=5000):
                self.click(self.CART_BUTTON)
            else:
                self.navigate_to(self.cart_url)
            
            self.wait(5000)
            
            if "verify" in self.page.url.lower() or self.is_visible("text=Please verify yourself", timeout=3000):
                self.logger.error("eBay verification page detected - bot detection triggered")
                self.take_screenshot("verification_page_detected")
                raise Exception("eBay requires human verification - please run test with headed mode or adjust automation settings")
            
            self.take_screenshot("cart_page")
            
        except Exception as e:
            self.logger.warning(f"Failed to navigate via icon, using direct URL: {str(e)}")
            self.navigate_to(self.cart_url)
    
    def is_cart_empty(self) -> bool:
        
        is_empty = self.is_visible(self.EMPTY_CART_MESSAGE, timeout=5000)
        
        if is_empty:
            self.logger.info("Shopping cart is empty")
        
        return is_empty
    
    def clear_cart(self) -> bool:
        
        try:
            self.logger.info("Clearing shopping cart")
            self.navigate_to_cart()
            
            if self.is_cart_empty():
                self.logger.info("Cart is already empty")
                return True
            
            removed_count = 0
            max_attempts = 20  # Safety limit
            
            while not self.is_cart_empty() and removed_count < max_attempts:
                try:
                    if self.is_visible(self.REMOVE_ITEM, timeout=3000):
                        self.click(self.REMOVE_ITEM)
                        removed_count += 1
                        self.logger.info(f"Removed item {removed_count}")
                        self.wait(1500)  # Wait for removal to complete
                    else:
                        break
                except Exception as e:
                    self.logger.warning(f"Failed to remove item: {str(e)}")
                    break
            
            is_empty = self.is_cart_empty()
            if is_empty:
                self.logger.info(f"Cart cleared successfully - removed {removed_count} items")
            else:
                self.logger.warning(f"Cart may still have items after removing {removed_count}")
            
            return is_empty
            
        except Exception as e:
            self.logger.error(f"Failed to clear cart: {str(e)}")
            return False
    
    def get_cart_items_count(self) -> int:
        
        try:
            items = self.page.locator(self.CART_ITEMS).all()
            count = len(items)
            self.logger.info(f"Cart contains {count} items")
            return count
        except:
            return 0
    
    def get_cart_items(self) -> List[Dict[str, any]]:
        
        items = []
        
        try:
            cart_items = self.page.locator(self.CART_ITEMS).all()
            
            for i, item in enumerate(cart_items):
                try:
                    title_elem = item.locator(self.ITEM_TITLE)
                    title = title_elem.text_content() if title_elem.count() > 0 else "Unknown"
                    
                    price_elem = item.locator(self.ITEM_PRICE)
                    price_text = price_elem.text_content() if price_elem.count() > 0 else "$0"
                    price = self.extract_price(price_text)
                    
                    qty_elem = item.locator(self.ITEM_QUANTITY)
                    quantity = 1
                    if qty_elem.count() > 0:
                        qty_value = qty_elem.first.get_attribute("value")
                        quantity = int(qty_value) if qty_value else 1
                    
                    items.append({
                        'title': title.strip(),
                        'price': price,
                        'quantity': quantity,
                        'total': price * quantity if price else 0,
                        'index': i
                    })
                    
                except Exception as e:
                    self.logger.debug(f"Failed to extract cart item {i}: {str(e)}")
                    continue
            
            self.logger.info(f"Extracted {len(items)} cart items")
            return items
            
        except Exception as e:
            self.logger.error(f"Failed to get cart items: {str(e)}")
            return []
    
    def extract_price(self, price_text: str) -> Optional[float]:
        try:
            import re
            if not price_text:
                return None
            price_match = re.search(r'\$?([\d,]+\.?\d*)', price_text.replace(',', ''))
            if price_match:
                return float(price_match.group(1))
            return None
        except:
            return None
    
    def get_subtotal(self) -> Optional[float]:
        try:
            if self.is_visible(self.SUBTOTAL, timeout=5000):
                subtotal_text = self.get_text(self.SUBTOTAL)
                return self.extract_price(subtotal_text)
            
            if self.is_visible(self.ALT_SUBTOTAL, timeout=3000):
                subtotal_text = self.get_text(self.ALT_SUBTOTAL)
                return self.extract_price(subtotal_text)
            
            self.logger.warning("Could not find subtotal element")
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get subtotal: {str(e)}")
            return None
    
    def get_cart_total(self) -> Optional[float]:
        
        try:
            if self.is_visible(self.CART_TOTAL, timeout=5000):
                total_text = self.get_text(self.CART_TOTAL)
                return self.extract_price(total_text)
            
            subtotal = self.get_subtotal()
            if subtotal:
                self.logger.info("Using subtotal as cart total")
                return subtotal
            
            items = self.get_cart_items()
            if items:
                calculated_total = sum(item['total'] for item in items)
                self.logger.info(f"Calculated total from items: ${calculated_total}")
                return calculated_total
            
            self.logger.warning("Could not determine cart total")
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get cart total: {str(e)}")
            return None
    
    def validate_cart_total(self, expected_max: float, tolerance: float = 0.01) -> bool:
        
        try:
            actual_total = self.get_cart_total()
            
            if actual_total is None:
                self.logger.error("Could not get cart total for validation")
                return False
            
            is_valid = actual_total <= (expected_max + tolerance)
            
            self.logger.info(
                f"Cart validation: Actual=${actual_total:.2f}, "
                f"Expected Max=${expected_max:.2f}, Valid={is_valid}"
            )
            
            return is_valid
            
        except Exception as e:
            self.logger.error(f"Cart validation failed: {str(e)}")
            return False
    
    @screenshot_on_failure
    def assert_cart_total_not_exceeds(
        self,
        budget_per_item: float,
        items_count: int
    ) -> tuple[bool, Dict[str, any]]:
        
        try:
            self.logger.info(
                f"Asserting cart total not exceeds: "
                f"${budget_per_item} x {items_count} = ${budget_per_item * items_count}"
            )
            
            cart_items = self.get_cart_items()
            actual_count = len(cart_items)
            cart_total = self.get_cart_total()
            expected_max = budget_per_item * items_count
            
            self.take_screenshot("cart_assertion_check")
            
            passed = True
            messages = []
            
            if actual_count != items_count:
                messages.append(
                    f"Item count mismatch: expected {items_count}, got {actual_count}"
                )
                self.logger.warning(messages[-1])
            
            if cart_total is None:
                passed = False
                messages.append("Could not retrieve cart total")
                self.logger.error(messages[-1])
            elif cart_total > expected_max:
                passed = False
                messages.append(
                    f"Cart total ${cart_total:.2f} exceeds budget ${expected_max:.2f}"
                )
                self.logger.error(messages[-1])
            else:
                messages.append(
                    f"Cart total ${cart_total:.2f} is within budget ${expected_max:.2f}"
                )
                self.logger.info(messages[-1])
            
            details = {
                'passed': passed,
                'total': cart_total,  # Changed from 'actual_total' to match test expectations
                'actual_total': cart_total,  # Keep for backward compatibility
                'expected_max': expected_max,
                'budget_per_item': budget_per_item,
                'expected_items': items_count,
                'actual_items': actual_count,
                'items': cart_items,
                'messages': messages
            }
            
            screenshot_name = "cart_assertion_passed" if passed else "cart_assertion_failed"
            self.take_screenshot(screenshot_name)
            
            return passed, details
            
        except Exception as e:
            self.logger.error(f"Cart assertion failed with exception: {str(e)}")
            self.take_screenshot("cart_assertion_exception")
            
            return False, {
                'passed': False,
                'error': str(e),
                'messages': [f"Exception during assertion: {str(e)}"]
            }
