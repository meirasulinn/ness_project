"""
Shopping Workflow - Facade Pattern Implementation
Provides simplified interface for complex shopping operations
Demonstrates Facade Design Pattern - simplifies subsystem interaction
"""
from typing import List, Dict, Tuple, Optional
from playwright.sync_api import Page
from pages.login_page import LoginPage
from core.search_manager import SearchManager
from core.cart_manager import CartManager
from utils.logger_config import LoggerConfig
from utils.config_manager import ConfigManager


class ShoppingWorkflow:
    """
    Shopping Workflow Facade
    Provides high-level interface for complete shopping scenarios
    Implements Facade Pattern to simplify complex operations
    """
    
    def __init__(self, page: Page):
        """
        Initialize Shopping Workflow
        
        Args:
            page: Playwright Page instance
        """
        self.page = page
        self.login_page = LoginPage(page)
        self.search_manager = SearchManager(page)
        self.cart_manager = CartManager(page)
        self.logger = LoggerConfig.get_logger(__name__)
        self.config = ConfigManager()
    
    def authenticate(self, email: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Authenticate user (if credentials provided)
        
        Args:
            email: User email (optional, reads from config if not provided)
            password: User password (optional, reads from config if not provided)
            
        Returns:
            True if authentication successful or not required, False otherwise
        """
        try:
            # Get credentials from config if not provided
            email = email or self.config.get('credentials.email', '')
            password = password or self.config.get('credentials.password', '')
            
            # Skip if no credentials
            if not email or not password:
                self.logger.info("No credentials provided, skipping authentication")
                return True
            
            self.logger.info("Attempting authentication")
            return self.login_page.login(email, password)
            
        except Exception as e:
            self.logger.error(f"Authentication failed: {str(e)}")
            return False
    
    def search_items_by_name_under_price(
        self,
        query: str,
        max_price: float,
        limit: int = 5
    ) -> List[str]:
        """
        Search for items with price constraint
        Implements searchItemsByNameUnderPrice requirement
        
        Args:
            query: Search query
            max_price: Maximum price per item
            limit: Maximum items to return
            
        Returns:
            List of product URLs
        """
        return self.search_manager.search_items_by_name_under_price(
            query,
            max_price,
            limit
        )
    
    def add_items_to_cart(self, urls: List[str]) -> Dict[str, any]:
        """
        Add multiple items to cart
        Implements addItemsToCart requirement
        
        Args:
            urls: List of product URLs
            
        Returns:
            Results dictionary
        """
        return self.cart_manager.add_items_to_cart(urls)
    
    def assert_cart_total_not_exceeds(
        self,
        budget_per_item: float,
        items_count: int
    ) -> Tuple[bool, Dict[str, any]]:
        """
        Assert cart total within budget
        Implements assertCartTotalNotExceeds requirement
        
        Args:
            budget_per_item: Budget per item
            items_count: Expected item count
            
        Returns:
            Tuple of (passed, details)
        """
        return self.cart_manager.assert_cart_total_not_exceeds(
            budget_per_item,
            items_count
        )
    
    def execute_complete_shopping_scenario(
        self,
        search_query: str,
        max_price: float,
        items_limit: int = 5,
        email: Optional[str] = None,
        password: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Execute complete shopping workflow
        Combines all operations in single facade method
        
        Args:
            search_query: Product search query
            max_price: Maximum price per item
            items_limit: Number of items to add to cart
            email: Optional email for authentication
            password: Optional password for authentication
            
        Returns:
            Complete workflow results
        """
        self.logger.info(
            f"\n{'#'*70}\n"
            f"# STARTING COMPLETE SHOPPING SCENARIO\n"
            f"# Query: {search_query}\n"
            f"# Max Price: ${max_price}\n"
            f"# Items Limit: {items_limit}\n"
            f"{'#'*70}\n"
        )
        
        workflow_results = {
            'scenario': {
                'query': search_query,
                'max_price': max_price,
                'items_limit': items_limit
            },
            'authentication': {'attempted': False, 'success': False},
            'search': {'executed': False, 'urls': []},
            'cart_addition': {'executed': False, 'results': {}},
            'cart_validation': {'executed': False, 'passed': False, 'details': {}},
            'overall_success': False
        }
        
        try:
            # Step 1: Authentication (if credentials provided)
            if email and password:
                self.logger.info("\n[STEP 1] Authentication")
                workflow_results['authentication']['attempted'] = True
                auth_success = self.authenticate(email, password)
                workflow_results['authentication']['success'] = auth_success
                
                if not auth_success:
                    self.logger.warning("Authentication failed, continuing without login")
            else:
                self.logger.info("\n[STEP 1] Skipping authentication (no credentials)")
            
            # Step 2: Search items
            self.logger.info("\n[STEP 2] Searching items")
            urls = self.search_items_by_name_under_price(
                search_query,
                max_price,
                items_limit
            )
            
            workflow_results['search']['executed'] = True
            workflow_results['search']['urls'] = urls
            workflow_results['search']['found_count'] = len(urls)
            
            if not urls:
                self.logger.error("No items found, aborting workflow")
                return workflow_results
            
            self.logger.info(f"Found {len(urls)} items")
            
            # Step 3: Add items to cart
            self.logger.info("\n[STEP 3] Adding items to cart")
            add_results = self.add_items_to_cart(urls)
            
            workflow_results['cart_addition']['executed'] = True
            workflow_results['cart_addition']['results'] = add_results
            
            if add_results['successful'] == 0:
                self.logger.error("No items added to cart, aborting workflow")
                return workflow_results
            
            # Step 4: Validate cart total
            self.logger.info("\n[STEP 4] Validating cart total")
            passed, details = self.assert_cart_total_not_exceeds(
                max_price,
                len(urls)
            )
            
            workflow_results['cart_validation']['executed'] = True
            workflow_results['cart_validation']['passed'] = passed
            workflow_results['cart_validation']['details'] = details
            
            # Overall success
            workflow_results['overall_success'] = (
                len(urls) > 0 and
                add_results['successful'] > 0 and
                passed
            )
            
            # Summary
            self.logger.info(
                f"\n{'#'*70}\n"
                f"# SHOPPING SCENARIO COMPLETE\n"
                f"# Overall Success: {'YES' if workflow_results['overall_success'] else 'NO'}\n"
                f"# Items Found: {len(urls)}\n"
                f"# Items Added: {add_results['successful']}/{add_results['total_items']}\n"
                f"# Cart Validation: {'PASSED' if passed else 'FAILED'}\n"
                f"{'#'*70}\n"
            )
            
            return workflow_results
            
        except Exception as e:
            self.logger.error(f"Workflow failed with exception: {str(e)}")
            workflow_results['error'] = str(e)
            return workflow_results
    
    def get_workflow_summary(self, results: Dict[str, any]) -> str:
        """
        Generate human-readable workflow summary
        
        Args:
            results: Workflow results dictionary
            
        Returns:
            Formatted summary string
        """
        summary_lines = [
            "="*70,
            "SHOPPING WORKFLOW SUMMARY",
            "="*70,
            f"Query: {results['scenario']['query']}",
            f"Max Price: ${results['scenario']['max_price']}",
            f"Items Limit: {results['scenario']['items_limit']}",
            "",
            f"Authentication: {'Success' if results['authentication']['success'] else 'Skipped/Failed'}",
            f"Items Found: {results['search'].get('found_count', 0)}",
            f"Items Added: {results['cart_addition']['results'].get('successful', 0)}",
            f"Cart Validation: {'PASSED' if results['cart_validation']['passed'] else 'FAILED'}",
            "",
            f"Overall Result: {'✓ SUCCESS' if results['overall_success'] else '✗ FAILED'}",
            "="*70
        ]
        
        return "\n".join(summary_lines)
