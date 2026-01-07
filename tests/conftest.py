"""
Pytest Configuration and Fixtures
Configures test environment, browser setup, and Allure reporting
"""
import pytest
import os
from pathlib import Path
from datetime import datetime
from playwright.sync_api import Browser, BrowserContext, Page, Playwright
from typing import Generator
from dotenv import load_dotenv

from utils.config_manager import ConfigManager
from utils.logger_config import LoggerConfig
from utils.data_reader import DataReader

# Load environment variables from .env file
load_dotenv()


# Initialize configuration and logger
config = ConfigManager()
logger = LoggerConfig.get_logger(__name__)


def pytest_configure(config):
    """Configure pytest session"""
    logger.info("="*70)
    logger.info("PYTEST SESSION STARTING")
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*70)


def pytest_sessionfinish(session, exitstatus):
    """Cleanup after pytest session"""
    logger.info("="*70)
    logger.info(f"PYTEST SESSION FINISHED - Exit Status: {exitstatus}")
    logger.info("="*70)


@pytest.fixture(scope="session")
def browser_config() -> dict:
    """
    Browser configuration fixture
    
    Returns:
        Dictionary with browser settings
    """
    return {
        'type': config.browser_type,
        'headless': config.headless,
        'slow_mo': config.get('browser.slow_mo', 100),
        'args': config.get('browser.args', []),
        'viewport': config.get('browser.viewport', {'width': 1920, 'height': 1080})
    }


@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    """
    Playwright instance fixture (session scope)
    
    Yields:
        Playwright instance
    """
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as playwright:
        logger.info("Playwright instance created")
        yield playwright
        logger.info("Playwright instance closed")


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright, browser_config: dict) -> Generator[Browser, None, None]:
    """
    Browser fixture (session scope - reused across tests)
    
    Args:
        playwright_instance: Playwright instance
        browser_config: Browser configuration
        
    Yields:
        Browser instance
    """
    browser_type = browser_config['type']
    
    logger.info(f"Launching {browser_type} browser")
    
    # Select browser type
    if browser_type == 'chromium':
        browser_obj = playwright_instance.chromium
    elif browser_type == 'firefox':
        browser_obj = playwright_instance.firefox
    elif browser_type == 'webkit':
        browser_obj = playwright_instance.webkit
    else:
        raise ValueError(f"Unsupported browser type: {browser_type}")
    
    # Launch browser
    browser_instance = browser_obj.launch(
        headless=browser_config['headless'],
        slow_mo=browser_config['slow_mo'],
        args=browser_config.get('args', [])
    )
    
    yield browser_instance
    
    logger.info(f"Closing {browser_type} browser")
    browser_instance.close()


@pytest.fixture(scope="function")
def context(browser: Browser, browser_config: dict) -> Generator[BrowserContext, None, None]:
    """
    Browser context fixture (function scope - fresh context per test)
    
    Args:
        browser: Browser instance
        browser_config: Browser configuration
        
    Yields:
        BrowserContext instance
    """
    logger.info("Creating new browser context")
    
    context_instance = browser.new_context(
        viewport=browser_config.get('viewport'),
        locale='en-US',
        timezone_id='America/New_York'
    )
    
    # Enable tracing if configured
    if config.get('performance.enable_tracing', False):
        context_instance.tracing.start(screenshots=True, snapshots=True)
    
    yield context_instance
    
    # Stop tracing and save
    if config.get('performance.enable_tracing', False):
        trace_path = Path("reports") / "traces" / f"trace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context_instance.tracing.stop(path=str(trace_path))
    
    logger.info("Closing browser context")
    context_instance.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """
    Page fixture (function scope - fresh page per test)
    
    Args:
        context: Browser context
        
    Yields:
        Page instance
    """
    logger.info("Creating new page")
    
    page_instance = context.new_page()
    
    # Set default timeout
    page_instance.set_default_timeout(config.default_timeout)
    
    yield page_instance
    
    # Screenshot on test completion
    if config.screenshot_enabled:
        try:
            screenshot_path = Path("screenshots") / "test_end" / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            page_instance.screenshot(path=str(screenshot_path))
        except:
            pass
    
    logger.info("Closing page")
    page_instance.close()


@pytest.fixture(scope="session")
def test_data() -> dict:
    """
    Test data fixture - loads data from test_data.json
    
    Returns:
        Test data dictionary
    """
    logger.info("Loading test data")
    reader = DataReader()
    data = reader.read_test_data()
    logger.info(f"Loaded {len(data.get('test_scenarios', []))} test scenarios")
    return data


@pytest.fixture(scope="function")
def workflow_context(page: Page) -> dict:
    """
    Workflow context fixture - provides common test context
    
    Args:
        page: Page instance
        
    Returns:
        Dictionary with workflow components
    """
    from core.shopping_workflow import ShoppingWorkflow
    
    workflow = ShoppingWorkflow(page)
    
    return {
        'page': page,
        'workflow': workflow,
        'config': config,
        'logger': logger
    }


# Pytest hooks for Allure reporting

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture test results for screenshot on failure
    """
    import allure
    
    outcome = yield
    report = outcome.get_result()
    
    # Attach screenshot on failure
    if report.when == "call" and report.failed:
        try:
            # Get page from test
            if 'page' in item.funcargs:
                page = item.funcargs['page']
                screenshot_bytes = page.screenshot()
                allure.attach(
                    screenshot_bytes,
                    name=f"failure_screenshot_{item.name}",
                    attachment_type=allure.attachment_type.PNG
                )
        except Exception as e:
            logger.error(f"Failed to capture failure screenshot: {str(e)}")


def pytest_collection_modifyitems(config, items):
    """
    Modify test collection - add markers dynamically
    """
    for item in items:
        # Add marker based on test name
        if "login" in item.nodeid.lower():
            item.add_marker(pytest.mark.login)
        if "search" in item.nodeid.lower():
            item.add_marker(pytest.mark.search)
        if "cart" in item.nodeid.lower():
            item.add_marker(pytest.mark.cart)


# Parametrization helpers

def get_enabled_test_scenarios(test_data: dict) -> list:
    """
    Get enabled test scenarios from test data
    
    Args:
        test_data: Test data dictionary
        
    Returns:
        List of enabled scenarios
    """
    scenarios = test_data.get('test_scenarios', [])
    enabled = [s for s in scenarios if s.get('enabled', True)]
    return enabled


@pytest.fixture(scope="session")
def enabled_scenarios(test_data: dict) -> list:
    """
    Fixture providing enabled test scenarios
    
    Args:
        test_data: Test data
        
    Returns:
        List of enabled scenarios
    """
    return get_enabled_test_scenarios(test_data)
