
from typing import List, Dict, Optional
from playwright.sync_api import Page
from pages.search_page import SearchPage
from utils.logger_config import LoggerConfig
from utils.config_manager import ConfigManager

class SearchManager:
    
    
    def __init__(self, page: Page):
        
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
        
        self.logger.info(
            f"Searching items: query='{query}', max_price=${max_price}, limit={limit}"
        )
        
        try:
            self.search_page.search_item(query)
            
            if not self.search_page.has_results():
                self.logger.warning("No search results found")
                return []
            
            self.search_page.apply_price_filter(max_price=max_price)
            
            collected_urls = []
            max_pages = self.config.get('pagination.max_pages_to_scan', 5)
            current_page = 1
            
            while len(collected_urls) < limit and current_page <= max_pages:
                self.logger.info(f"Scanning page {current_page}")
                
                results = self.search_page.get_search_results(max_results=50)
                
                filtered_results = self.search_page.filter_items_by_price(
                    results,
                    max_price
                )
                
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
                
                if len(collected_urls) >= limit:
                    break
                
                if not self.search_page.has_next_page():
                    self.logger.info("No more pages available")
                    break
                
                if not self.search_page.go_to_next_page():
                    self.logger.warning("Failed to navigate to next page")
                    break
                
                current_page += 1
            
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
        
        details = []
        
        for i, url in enumerate(urls):
            self.logger.info(f"Getting details for item {i+1}/{len(urls)}")
            
            try:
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
        
        actual_count = len(urls)
        passed = actual_count >= expected_min
        
        self.logger.info(
            f"Search validation: Expected minimum {expected_min}, "
            f"Got {actual_count} - {'PASS' if passed else 'FAIL'}"
        )
        
        return passed
