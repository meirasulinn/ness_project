
from typing import List, Dict, Tuple
from playwright.sync_api import Page
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from utils.logger_config import LoggerConfig

class CartManager:
    
    
    def __init__(self, page: Page):
        
        self.page = page
        self.product_page = ProductPage(page)
        self.cart_page = CartPage(page)
        self.logger = LoggerConfig.get_logger(__name__)
    
    def add_items_to_cart(self, urls: List[str]) -> Dict[str, any]:
        
        self.logger.info(f"Adding {len(urls)} items to cart")
        
        results = {
            'total_items': len(urls),
            'successful': 0,
            'failed': 0,
            'items': []
        }
        
        for i, url in enumerate(urls):
            try:
                self.logger.info(f"\n{'='*60}")
                self.logger.info(f"Processing item {i+1}/{len(urls)}")
                self.logger.info(f"URL: {url}")
                self.logger.info(f"{'='*60}")
                
                self.product_page.navigate_to_product(url)
                
                product_title = self.product_page.get_product_title()
                product_price = self.product_page.get_product_price()
                
                self.logger.info(f"Product: {product_title}")
                self.logger.info(f"Price: ${product_price}")
                
                success = self.product_page.add_to_cart_with_variants(quantity=1)
                
                if success:
                    results['successful'] += 1
                    results['items'].append({
                        'index': i,
                        'url': url,
                        'title': product_title,
                        'price': product_price,
                        'status': 'added',
                        'success': True
                    })
                    self.logger.info(f"Successfully added item {i+1}")
                    
                    try:
                        self.product_page.page.keyboard.press("Escape")
                        self.product_page.wait(1000)
                        
                        self.product_page.page.evaluate("window.scrollTo(0, 0)")
                        self.product_page.wait(500)
                        
                        ebay_logo = self.product_page.page.locator("#gh-logo, a[aria-label='eBay Home']").first
                        ebay_logo.click(timeout=5000)
                        self.product_page.wait(2000)
                        self.logger.info("Clicked eBay logo - returned to homepage")
                    except Exception as nav_error:
                        self.logger.warning(f"Could not navigate back: {str(nav_error)}")
                else:
                    results['failed'] += 1
                    results['items'].append({
                        'index': i,
                        'url': url,
                        'title': product_title,
                        'price': product_price,
                        'status': 'failed',
                        'success': False,
                        'error': 'Failed to add to cart'
                    })
                    self.logger.warning(f"Failed to add item {i+1}")
                
            except Exception as e:
                results['failed'] += 1
                results['items'].append({
                    'index': i,
                    'url': url,
                    'status': 'error',
                    'success': False,
                    'error': str(e)
                })
                self.logger.error(f"Exception adding item {i+1}: {str(e)}")
        
        self.logger.info(f"\n{'='*60}")
        self.logger.info(f"Add to Cart Summary:")
        self.logger.info(f"Total Items: {results['total_items']}")
        self.logger.info(f"Successful: {results['successful']}")
        self.logger.info(f"Failed: {results['failed']}")
        self.logger.info(f"{'='*60}\n")
        
        return results
    
    def assert_cart_total_not_exceeds(
        self,
        budget_per_item: float,
        items_count: int
    ) -> Tuple[bool, Dict[str, any]]:
        
        self.logger.info(
            f"\n{'='*60}\n"
            f"Asserting Cart Total Not Exceeds:\n"
            f"Budget Per Item: ${budget_per_item}\n"
            f"Items Count: {items_count}\n"
            f"Expected Maximum: ${budget_per_item * items_count}\n"
            f"{'='*60}"
        )
        
        self.logger.info("Waiting 5 seconds before accessing cart to avoid bot detection...")
        import time
        time.sleep(5)
        
        try:
            self.cart_page.navigate_to_cart()
            
            passed, details = self.cart_page.assert_cart_total_not_exceeds(
                budget_per_item,
                items_count
            )
            
            if passed:
                self.logger.info(f"ASSERTION PASSED: Cart total is within budget")
            else:
                self.logger.error(f"ASSERTION FAILED: Cart total exceeds budget")
            
            for message in details.get('messages', []):
                self.logger.info(f"  - {message}")
            
            return passed, details
            
        except Exception as e:
            self.logger.error(f"Cart assertion failed with exception: {str(e)}")
            return False, {
                'passed': False,
                'error': str(e),
                'messages': [f"Exception during cart assertion: {str(e)}"]
            }
    
    def get_cart_summary(self) -> Dict[str, any]:
        
        try:
            self.cart_page.navigate_to_cart()
            
            items = self.cart_page.get_cart_items()
            total = self.cart_page.get_cart_total()
            
            summary = {
                'item_count': len(items),
                'items': items,
                'total': total,
                'is_empty': self.cart_page.is_cart_empty()
            }
            
            self.logger.info(
                f"Cart Summary: {summary['item_count']} items, "
                f"Total: ${summary['total']}"
            )
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to get cart summary: {str(e)}")
            return {
                'error': str(e),
                'item_count': 0,
                'total': 0
            }
