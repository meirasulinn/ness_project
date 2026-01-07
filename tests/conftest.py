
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

load_dotenv()

config = ConfigManager()
logger = LoggerConfig.get_logger(__name__)

def pytest_configure(config):
    
    logger.info("="*70)
    logger.info("PYTEST SESSION STARTING")
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*70)

def pytest_sessionfinish(session, exitstatus):
    
    logger.info("="*70)
    logger.info(f"PYTEST SESSION FINISHED - Exit Status: {exitstatus}")
    logger.info("="*70)

@pytest.fixture(scope="session")
def browser_config() -> dict:
    
    return {
        'type': config.browser_type,
        'headless': config.headless,
        'slow_mo': config.get('browser.slow_mo', 100),
        'args': config.get('browser.args', []),
        'viewport': config.get('browser.viewport', {'width': 1920, 'height': 1080})
    }

@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as playwright:
        logger.info("Playwright instance created")
        yield playwright
        logger.info("Playwright instance closed")

@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright, browser_config: dict) -> Generator[Browser, None, None]:
    
    browser_type = browser_config['type']
    
    logger.info(f"Launching {browser_type} browser")
    
    if browser_type == 'chromium':
        browser_obj = playwright_instance.chromium
    elif browser_type == 'firefox':
        browser_obj = playwright_instance.firefox
    elif browser_type == 'webkit':
        browser_obj = playwright_instance.webkit
    else:
        raise ValueError(f"Unsupported browser type: {browser_type}")
    
    launch_options = {
        'headless': browser_config['headless'],
        'slow_mo': browser_config['slow_mo']
    }
    
    if browser_config.get('args'):
        launch_options['args'] = browser_config['args']
    
    browser_instance = browser_obj.launch(**launch_options)
    
    yield browser_instance
    
    logger.info(f"Closing {browser_type} browser")
    browser_instance.close()

@pytest.fixture(scope="function")
def context(browser: Browser, browser_config: dict) -> Generator[BrowserContext, None, None]:
    
    logger.info("Creating new browser context")
    
    context_instance = browser.new_context(
        no_viewport=True,  # Let browser use full screen
        locale='en-US',
        timezone_id='America/New_York',
        geolocation={'longitude': -74.0060, 'latitude': 40.7128},  # New York coordinates
        permissions=['geolocation'],
        color_scheme='light',
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        ignore_https_errors=True
    )
    
    if config.get('performance.enable_tracing', False):
        context_instance.tracing.start(screenshots=True, snapshots=True)
    
    yield context_instance
    
    if config.get('performance.enable_tracing', False):
        trace_path = Path("reports") / "traces" / f"trace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        context_instance.tracing.stop(path=str(trace_path))
    
    logger.info("Closing browser context")
    context_instance.close()

@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    
    logger.info("Creating new page")
    
    page_instance = context.new_page()
    
    page_instance.set_default_timeout(config.default_timeout)
    
    yield page_instance
    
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
    
    logger.info("Loading test data")
    reader = DataReader()
    data = reader.read_test_data()
    logger.info(f"Loaded {len(data.get('test_scenarios', []))} test scenarios")
    return data

@pytest.fixture(scope="function")
def workflow_context(page: Page) -> dict:
    
    from core.shopping_workflow import ShoppingWorkflow
    
    workflow = ShoppingWorkflow(page)
    
    return {
        'page': page,
        'workflow': workflow,
        'config': config,
        'logger': logger
    }

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    
    import allure
    
    outcome = yield
    report = outcome.get_result()
    
    if report.when == "call" and report.failed:
        try:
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
    
    for item in items:
        if "login" in item.nodeid.lower():
            item.add_marker(pytest.mark.login)
        if "search" in item.nodeid.lower():
            item.add_marker(pytest.mark.search)
        if "cart" in item.nodeid.lower():
            item.add_marker(pytest.mark.cart)

def get_enabled_test_scenarios(test_data: dict) -> list:
    
    scenarios = test_data.get('test_scenarios', [])
    enabled = [s for s in scenarios if s.get('enabled', True)]
    return enabled

@pytest.fixture(scope="session")
def enabled_scenarios(test_data: dict) -> list:
    
    return get_enabled_test_scenarios(test_data)

def pytest_generate_tests(metafunc):
    
    if "scenario_data" in metafunc.fixturenames:
        reader = DataReader()
        test_data = reader.read_test_data()
        scenarios = [s for s in test_data.get('test_scenarios', []) if s.get('enabled', True)]
        
        if scenarios:
            ids = [s.get('scenario_id', f"scenario_{i}") for i, s in enumerate(scenarios)]
            metafunc.parametrize("scenario_data", scenarios, ids=ids)
