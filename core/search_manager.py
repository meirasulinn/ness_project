"""
Search Manager - Search and Filtering Business Logic
Implements searchItemsByNameUnderPrice functionality
Follows Single Responsibility Principle - handles only search operations
"""
from typing import List, Dict, Optional
from playwright.sync_api import Page
from pages.search_page import SearchPage
from utils.logger_config import LoggerConfig
from utils.config_manager import ConfigManager


class SearchManager:
    """
    Manages product search with price filtering and pagination
    Implements the main search requirement: searchItemsByNameUnderPrice
    """
    
    def __init__(self, page: Page):
        """
        Initialize Search Manager
        
        Args:
            page: Playwright Page instance
        """
        self.page = page
        self.search_page = SearchPage(page)
        self.logger = LoggerConfig.get_logger(__name__)
        self.config = ConfigManager()
    
    def search_items_by_name_under_price(
        self,
        query: str,
        max_price: float,
        limit: int = 5
    ) -> List[str]:
        """
        Search for items matching query with price constraint
        Main implementation of searchItemsByNameUnderPrice requirement
        
        Args:
            query: Search query string
            max_price: Maximum price threshold
            limit: Maximum number of items to return (default: 5)
            
        Returns:
            List of product URLs matching criteria (up to limit)
            
        Algorithm:
            1. Perform search with query
            2. Apply price filter if available
            3. Extract items matching price criteria
            4. If insufficient results, navigate to next page
            5. Continue until limit reached or no more pages
        """
        self.logger.info(
            f"Searching items: query='{query}', max_price=${max_price}, limit={limit}"
        )
        
        try:
            # Step 1: Perform search
            self.search_page.search_item(query)
            
            # Check if results exist
            if not self.search_page.has_results():
                self.logger.warning("No search results found")
                return []
            
            # Step 2: Apply price filter
            self.search_page.apply_price_filter(max_price=max_price)
            
            # Step 3: Collect items across pages
            collected_urls = []
            max_pages = self.config.get('pagination.max_pages_to_scan', 5)
            current_page = 1
            
            while len(collected_urls) < limit and current_page <= max_pages:
                self.logger.info(f"Scanning page {current_page}")
                
                # Get search results from current page
                results = self.search_page.get_search_results(max_results=50)
                
                # Filter by price
                filtered_results = self.search_page.filter_items_by_price(
                    results,
                    max_price
                )
                
                # Extract URLs
                for item in filtered_results:
                    if len(collected_urls) >= limit:
                        break
                    
                    url = item.get('url', '')
                    if url and url not in collected_urls:
                        collected_urls.append(url)
                        self.logger.debug(
                            f"Item {len(collected_urls)}: {item.get('title')} - "
                            f"${item.get('price')}"
                        )
                
                # Check if we have enough items
                if len(collected_urls) >= limit:
                    break
                
                # Check if next page exists
                if not self.search_page.has_next_page():
                    self.logger.info("No more pages available")
                    break
                
                # Navigate to next page
                if not self.search_page.go_to_next_page():
                    self.logger.warning("Failed to navigate to next page")
                    break
                
                current_page += 1
            
            # Return limited results
            final_urls = collected_urls[:limit]
            
            self.logger.info(
                f"Search completed: Found {len(final_urls)} items "
                f"(scanned {current_page} pages)"
            )
            
            return final_urls
            
        except Exception as e:
            self.logger.error(f"Search failed: {str(e)}")
            return []
    
    def get_items_details(self, urls: List[str]) -> List[Dict[str, any]]:
        """
        Get detailed information for items
        
        Args:
            urls: List of product URLs
            
        Returns:
            List of dictionaries with item details
        """
        details = []
        
        for i, url in enumerate(urls):
            self.logger.info(f"Getting details for item {i+1}/{len(urls)}")
            
            try:
                # Navigate and extract basic info from URL parameters if possible
                # This is a lightweight operation without full page load
                details.append({
                    'url': url,
                    'index': i,
                    'status': 'pending'
                })
                
            except Exception as e:
                self.logger.error(f"Failed to get details for {url}: {str(e)}")
        
        return details
    
    def validate_search_results(
        self,
        urls: List[str],
        expected_min: int = 1
    ) -> bool:
        """
        Validate search results meet minimum requirements
        
        Args:
            urls: List of product URLs
            expected_min: Minimum expected results
            
        Returns:
            True if validation passes, False otherwise
        """
        actual_count = len(urls)
        passed = actual_count >= expected_min
        
        self.logger.info(
            f"Search validation: Expected minimum {expected_min}, "
            f"Got {actual_count} - {'PASS' if passed else 'FAIL'}"
        )
        
        return passed
