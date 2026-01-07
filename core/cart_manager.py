"""
Cart Manager - Shopping Cart Business Logic
Implements addItemsToCart and cart validation functionality
"""
from typing import List, Dict, Tuple
from playwright.sync_api import Page
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from utils.logger_config import LoggerConfig


class CartManager:
    """
    Manages shopping cart operations
    Implements addItemsToCart and assertCartTotalNotExceeds requirements
    """
    
    def __init__(self, page: Page):
        """
        Initialize Cart Manager
        
        Args:
            page: Playwright Page instance
        """
        self.page = page
        self.product_page = ProductPage(page)
        self.cart_page = CartPage(page)
        self.logger = LoggerConfig.get_logger(__name__)
    
    def add_items_to_cart(self, urls: List[str]) -> Dict[str, any]:
        """
        Add multiple items to cart
        Main implementation of addItemsToCart requirement
        
        Args:
            urls: List of product URLs to add
            
        Returns:
            Dictionary with results summary
            
        Process:
            1. Loop through each URL
            2. Navigate to product page
            3. Select random variants if available
            4. Add to cart
            5. Take screenshot and log
            6. Return to continue shopping
        """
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
                
                # Navigate to product page
                self.product_page.navigate_to_product(url)
                
                # Get product details
                product_title = self.product_page.get_product_title()
                product_price = self.product_page.get_product_price()
                
                self.logger.info(f"Product: {product_title}")
                self.logger.info(f"Price: ${product_price}")
                
                # Attempt to add to cart with variants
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
                    self.logger.info(f"✓ Successfully added item {i+1}")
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
                    self.logger.warning(f"✗ Failed to add item {i+1}")
                
            except Exception as e:
                results['failed'] += 1
                results['items'].append({
                    'index': i,
                    'url': url,
                    'status': 'error',
                    'success': False,
                    'error': str(e)
                })
                self.logger.error(f"✗ Exception adding item {i+1}: {str(e)}")
        
        # Summary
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
        """
        Assert cart total does not exceed budget
        Main implementation of assertCartTotalNotExceeds requirement
        
        Args:
            budget_per_item: Budget allocated per item
            items_count: Expected number of items in cart
            
        Returns:
            Tuple of (assertion_passed, details_dict)
            
        Process:
            1. Navigate to cart
            2. Extract cart total
            3. Calculate expected maximum (budget_per_item * items_count)
            4. Verify actual total <= expected maximum
            5. Take screenshot
            6. Return validation result
        """
        self.logger.info(
            f"\n{'='*60}\n"
            f"Asserting Cart Total Not Exceeds:\n"
            f"Budget Per Item: ${budget_per_item}\n"
            f"Items Count: {items_count}\n"
            f"Expected Maximum: ${budget_per_item * items_count}\n"
            f"{'='*60}"
        )
        
        try:
            # Navigate to cart
            self.cart_page.navigate_to_cart()
            
            # Perform assertion using CartPage method
            passed, details = self.cart_page.assert_cart_total_not_exceeds(
                budget_per_item,
                items_count
            )
            
            # Log results
            if passed:
                self.logger.info(f"✓ ASSERTION PASSED: Cart total is within budget")
            else:
                self.logger.error(f"✗ ASSERTION FAILED: Cart total exceeds budget")
            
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
        """
        Get current cart summary
        
        Returns:
            Dictionary with cart details
        """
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
