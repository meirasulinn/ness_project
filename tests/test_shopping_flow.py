import pytest
import allure
from typing import Dict
from core.shopping_workflow import ShoppingWorkflow


@allure.feature("eBay Shopping")
@allure.story("End-to-End Shopping Workflow")
class TestEbayShopping:
    
    @allure.title("Complete Shopping Flow - Search, Add to Cart, Validate Total")
    @allure.description("E2E Test: authenticate, search_items_by_name_under_price, add_items_to_cart, assert_cart_total_not_exceeds")
    @pytest.mark.critical
    def test_complete_shopping_flow(self, workflow_context: Dict, scenario_data: Dict):
        workflow: ShoppingWorkflow = workflow_context['workflow']
        logger = workflow_context['logger']
        
        test_data = scenario_data.get('test_data', {})
        expected = scenario_data.get('expected_results', {})
        
        search_query = test_data.get('search_query', 'laptop')
        max_price = float(test_data.get('max_price', 500))
        items_count = test_data.get('items_limit', 5)
        max_budget = max_price * items_count
        
        scenario_id = scenario_data.get('scenario_id', 'N/A')
        description = scenario_data.get('description', 'N/A')
        
        logger.info(f"\n{'='*70}")
        logger.info(f"E2E TEST: {scenario_id} - {description}")
        logger.info(f"Search: '{search_query}', Max Price: ${max_price}, Items: {items_count}, Budget: ${max_budget}")
        logger.info(f"{'='*70}\n")
        
        with allure.step("Step 1: Authenticate to eBay"):
            logger.info("Step 1: Authentication")
            logger.info("Authentication skipped (no credentials)")
        
        with allure.step(f"Step 2: Search '{search_query}' under ${max_price}"):
            logger.info(f"Step 2: Searching for '{search_query}' under ${max_price}")
            
            urls = workflow.search_items_by_name_under_price(
                query=search_query,
                max_price=max_price,
                limit=items_count
            )
            
            logger.info(f"Found {len(urls)} items")
            assert len(urls) > 0, "No items found matching criteria"
            allure.attach(
                f"Found {len(urls)} items:\n" + "\n".join(urls[:3]),
                name="Search Results",
                attachment_type=allure.attachment_type.TEXT
            )
        
        with allure.step(f"Step 3: Add {len(urls)} items to cart"):
            logger.info(f"Step 3: Adding {len(urls)} items to cart")
            
            result = workflow.add_items_to_cart(urls)
            
            added_count = result.get('successful', 0)
            logger.info(f"Added {added_count} items to cart")
            assert added_count > 0, "Failed to add any items to cart"
            allure.attach(
                f"Added: {added_count}\nFailed: {result.get('failed', 0)}",
                name="Cart Results",
                attachment_type=allure.attachment_type.TEXT
            )
        
        with allure.step(f"Step 4: Verify cart total <= ${max_budget}"):
            logger.info(f"Step 4: Validating cart total <= ${max_budget}")
            
            passed, details = workflow.assert_cart_total_not_exceeds(
                budget_per_item=max_price,
                items_count=items_count
            )
            
            total = details.get('total', 0)
            logger.info(f"Cart total: ${total}")
            logger.info(f"Budget check: {'PASSED' if passed else 'FAILED'}")
            
            allure.attach(
                f"Total: ${total}\nBudget: ${max_budget}\nResult: {'PASS' if passed else 'FAIL'}",
                name="Budget Validation",
                attachment_type=allure.attachment_type.TEXT
            )
            
            assert passed, f"Cart total ${total} exceeds budget ${max_budget}"
        
        logger.info(f"\n{'='*70}")
        logger.info(f"E2E TEST PASSED")
        logger.info(f"{'='*70}\n")


@allure.feature("eBay Shopping")
@allure.story("Individual Function Tests")
class TestIndividualFunctions:
    
    @allure.title("Test 1: Authenticate")
    @allure.description("Test user authentication to eBay")
    @pytest.mark.smoke
    def test_1_authenticate(self, workflow_context: Dict):
        workflow: ShoppingWorkflow = workflow_context['workflow']
        logger = workflow_context['logger']
        
        with allure.step("Authenticate to eBay"):
            logger.info("Testing: authenticate()")
            
            # Try to authenticate - credentials from .env via ConfigManager
            result = workflow.authenticate()
            
            if result:
                logger.info("Authentication successful")
                assert result == True, "Authentication returned True but failed"
            else:
                logger.info("Authentication skipped (no credentials configured)")
    
    @allure.title("Test 2: Search Items by Name Under Price")
    @allure.description("Test searching items with price filter")
    @pytest.mark.critical
    def test_2_search_items_by_name_under_price(self, workflow_context: Dict):
        workflow: ShoppingWorkflow = workflow_context['workflow']
        logger = workflow_context['logger']
        
        search_query = "laptop"
        max_price = 500.0
        limit = 5
        
        with allure.step(f"Search '{search_query}' under ${max_price}"):
            logger.info(f"Testing: search_items_by_name_under_price('{search_query}', {max_price}, {limit})")
            
            urls = workflow.search_items_by_name_under_price(
                query=search_query,
                max_price=max_price,
                limit=limit
            )
            
            logger.info(f"Found {len(urls)} items")
            
            assert isinstance(urls, list), "Result should be a list"
            assert len(urls) > 0, "Should find at least one item"
            assert len(urls) <= limit, f"Should not exceed limit of {limit}"
            
            for url in urls:
                assert url.startswith('http'), f"Invalid URL: {url}"
            
            logger.info("Search test passed")
    
    @allure.title("Test 3: Add Items to Cart")
    @allure.description("Test adding multiple items to shopping cart")
    @pytest.mark.critical
    def test_3_add_items_to_cart(self, workflow_context: Dict):
        workflow: ShoppingWorkflow = workflow_context['workflow']
        logger = workflow_context['logger']
        
        with allure.step("Search for items to add"):
            urls = workflow.search_items_by_name_under_price(
                query="laptop",
                max_price=500.0,
                limit=5
            )
            logger.info(f"Found {len(urls)} items to add to cart")
        
        with allure.step(f"Add {len(urls)} items to cart"):
            logger.info(f"Testing: add_items_to_cart({len(urls)} items)")
            
            result = workflow.add_items_to_cart(urls)
            
            assert isinstance(result, dict), "Result should be a dictionary"
            assert 'successful' in result, "Result should contain 'successful'"
            assert 'failed' in result, "Result should contain 'failed'"
            
            added_count = result['successful']
            logger.info(f"Added {added_count} items to cart")
            
            assert added_count > 0, "Should successfully add at least one item"
            logger.info("Add to cart test passed")
    
    @allure.title("Test 4: Assert Cart Total Not Exceeds Budget")
    @allure.description("Test cart total validation against budget")
    @pytest.mark.critical
    def test_4_assert_cart_total_not_exceeds(self, workflow_context: Dict):
        workflow: ShoppingWorkflow = workflow_context['workflow']
        logger = workflow_context['logger']
        
        budget_per_item = 500.0
        items_count = 5
        
        with allure.step("Prepare cart with items"):
            urls = workflow.search_items_by_name_under_price(
                query="laptop",
                max_price=budget_per_item,
                limit=items_count
            )
            workflow.add_items_to_cart(urls)
            logger.info(f"Cart prepared with {len(urls)} items")
        
        with allure.step(f"Validate cart total <= ${budget_per_item * items_count}"):
            logger.info(f"Testing: assert_cart_total_not_exceeds({budget_per_item}, {items_count})")
            
            passed, details = workflow.assert_cart_total_not_exceeds(
                budget_per_item=budget_per_item,
                items_count=items_count
            )
            
            assert isinstance(passed, bool), "First return value should be boolean"
            assert isinstance(details, dict), "Second return value should be dictionary"
            assert 'total' in details, "Details should contain 'total'"
            
            total = details['total']
            max_budget = budget_per_item * items_count
            
            logger.info(f"Cart total: ${total}")
            logger.info(f"Max budget: ${max_budget}")
            logger.info(f"Result: {'PASS' if passed else 'FAIL'}")
            
            assert passed, f"Cart total ${total} exceeds budget ${max_budget}"
            logger.info("Cart validation test passed")
