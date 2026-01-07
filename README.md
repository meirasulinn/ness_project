# eBay Test Automation Framework

## Overview
Automated testing framework for eBay shopping flow using Python, Playwright, and Pytest. The framework implements four core shopping functions with comprehensive test coverage.

---

## Prerequisites

### System Requirements
- Python 3.13 or higher
- Windows 11 (tested) / Linux / macOS
- 4GB RAM minimum
- Internet connection

### Installation

1. Clone or extract the project
2. Navigate to project directory:



3. Create and activate virtual environment:
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

4. Install Python dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

5. Install Allure CLI (for interactive reports):

**Windows (Manual Installation):**
```powershell
# Download Allure 2.30.0
$allureUrl = "https://github.com/allure-framework/allure2/releases/download/2.30.0/allure-2.30.0.zip"
Invoke-WebRequest -Uri $allureUrl -OutFile $env:TEMP\allure.zip

# Extract to C:\allure
Expand-Archive -Path $env:TEMP\allure.zip -DestinationPath C:\allure -Force

# Add to PATH (User level)
$allureBin = "C:\allure\allure-2.30.0\bin"
$currentPath = [System.Environment]::GetEnvironmentVariable('Path', [System.EnvironmentVariableTarget]::User)
[System.Environment]::SetEnvironmentVariable('Path', "$currentPath;$allureBin", [System.EnvironmentVariableTarget]::User)

# Refresh PATH in current session
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Verify installation
allure --version
```

**Install Node.js (required for Allure web server):**
```powershell
winget install OpenJS.NodeJS --accept-source-agreements --accept-package-agreements
```

**Verify All Prerequisites:**
```powershell
python --version      # Should show Python 3.13+
allure --version      # Should show 2.30.0
node --version        # Should show v25.2.1 or higher
playwright --version  # Should show 1.48.0 or higher
```

---

## Running Tests

### Run E2E Test (Complete Flow) - Data-Driven
The E2E test is **data-driven** and loads test scenarios from `config/test_data.json`.

```bash
# Run all E2E scenarios (3 tests: TC001, TC002, TC004)
pytest tests/test_shopping_flow.py::TestEbayShopping -v -s
```

```bash
# Run specific scenario
pytest tests/test_shopping_flow.py::TestEbayShopping::test_complete_shopping_flow[TC001] -v -s
pytest tests/test_shopping_flow.py::TestEbayShopping::test_complete_shopping_flow[TC002] -v -s
pytest tests/test_shopping_flow.py::TestEbayShopping::test_complete_shopping_flow[TC004] -v -s
```

The E2E test automatically creates multiple test instances based on enabled scenarios in `test_data.json`:
- **TC001**: shoes, max_price=$220, 5 items
- **TC002**: laptop, max_price=$1000, 3 items  
- **TC004**: python programming book, max_price=$50, 5 items

### Run All Tests (E2E + Individual)
```bash
pytest tests/test_shopping_flow.py -v -s
```
Runs 7 tests total: 3 E2E scenarios + 4 individual function tests.

### Run Individual Function Tests
```bash
pytest tests/test_shopping_flow.py::TestIndividualFunctions -v -s
```
Runs only the 4 individual function tests.

### Run Specific Test
```bash
# Test 1: Authenticate
pytest tests/test_shopping_flow.py::TestIndividualFunctions::test_1_authenticate -v -s

# Test 2: Search
pytest tests/test_shopping_flow.py::TestIndividualFunctions::test_2_search_items_by_name_under_price -v -s

# Test 3: Add to Cart
pytest tests/test_shopping_flow.py::TestIndividualFunctions::test_3_add_items_to_cart -v -s

# Test 4: Cart Validation
pytest tests/test_shopping_flow.py::TestIndividualFunctions::test_4_assert_cart_total_not_exceeds -v -s
```

### Run with HTML Report
```bash
pytest tests/test_shopping_flow.py -v -s --html=reports/html_report.html --self-contained-html
```
Open `reports/html_report.html` in browser after test completion.

### Run with Allure Report
```bash
pytest tests/test_shopping_flow.py --alluredir=reports/allure-results
allure serve reports/allure-results
```
Generates interactive Allure report with detailed test results.

### Run in Headless Mode
Modify `config/test_config.yaml`:
```yaml
browser:
  headless: true
```

---

## Architecture

### Design Patterns
- **Page Object Model (POM)**: Each web page is represented as a class
- **Singleton**: Configuration management
- **Strategy**: Data reader supports multiple formats (JSON, CSV, YAML)
- **Facade**: ShoppingWorkflow provides simplified interface
- **Decorator**: Error handling and screenshots

### SOLID Principles
- **Single Responsibility**: Each class has one clear purpose
- **Open/Closed**: Extensible without modification
- **Liskov Substitution**: Derived classes are substitutable
- **Interface Segregation**: Focused interfaces
- **Dependency Inversion**: Depend on abstractions

### Project Structure
```
ness_project/
├── config/
│   ├── test_config.yaml      # Browser and test configuration
│   └── test_data.json         # Test data and scenarios
│
├── pages/                     # Page Object Model
│   ├── base_page.py          # Base page with common methods
│   ├── login_page.py         # Login functionality
│   ├── search_page.py        # Search page interactions
│   ├── product_page.py       # Product page interactions
│   └── cart_page.py          # Cart page interactions
│
├── core/                      # Business logic
│   ├── search_manager.py     # Search operations
│   ├── cart_manager.py       # Cart operations
│   └── shopping_workflow.py  # Main workflow orchestrator
│
├── utils/
│   ├── data_reader.py        # Data file reader (JSON/CSV/YAML)
│   ├── logger_config.py      # Logging configuration
│   ├── screenshot_helper.py  # Screenshot utilities
│   └── decorators.py         # Error handling decorators
│
└── tests/
    ├── conftest.py           # Pytest fixtures
    └── test_shopping_flow.py # Test cases
```

---

## Core Functions

### 1. authenticate()
**Purpose**: User authentication  
**Location**: `core/shopping_workflow.py`  
**Implementation**: `pages/login_page.py`

```python
def authenticate(email: str, password: str) -> bool
```

**Returns**: `True` if login successful, `False` otherwise

### 2. search_items_by_name_under_price()
**Purpose**: Search for items within price range  
**Location**: `core/search_manager.py`

```python
def search_items_by_name_under_price(
    query: str, 
    max_price: float, 
    limit: int
) -> List[str]
```

**Returns**: List of product URLs

### 3. add_items_to_cart()
**Purpose**: Add items to shopping cart  
**Location**: `core/cart_manager.py`

```python
def add_items_to_cart(urls: List[str]) -> Dict
```

**Returns**: Dictionary with success/failure counts

### 4. assert_cart_total_not_exceeds()
**Purpose**: Validate cart total within budget  
**Location**: `core/cart_manager.py`

```python
def assert_cart_total_not_exceeds(
    budget_per_item: float, 
    items_count: int
) -> Tuple[bool, Dict]
```

**Returns**: Tuple of (passed: bool, details: dict)

---

## Test Coverage

### Test Suites
1. **TestEbayShopping**: End-to-end complete shopping flow (E2E) - **Data-Driven**
2. **TestIndividualFunctions**: Individual tests for each of the 4 main functions - Hardcoded

### Total Tests: 7
- **E2E workflow tests: 3** (data-driven from test_data.json)
  - TC001: shoes scenario
  - TC002: laptop scenario  
  - TC004: python book scenario
- **Individual function tests: 4** (one per function with hardcoded values)
  - test_1_authenticate
  - test_2_search_items_by_name_under_price
  - test_3_add_items_to_cart
  - test_4_assert_cart_total_not_exceeds

### Data-Driven Testing
The E2E test uses **pytest parametrization** to automatically generate test instances from `config/test_data.json`. 

**How it works:**
1. `conftest.py` contains `pytest_generate_tests()` that loads enabled scenarios
2. Each enabled scenario in `test_data.json` creates a separate test execution
3. Test data (search_query, max_price, items_limit) is read from JSON
4. To add more scenarios, edit `test_data.json` and set `"enabled": true`

**Example scenario:**
```json
{
  "scenario_id": "TC001",
  "description": "Search for shoes under budget",
  "enabled": true,
  "test_data": {
    "search_query": "shoes",
    "max_price": 220,
    "items_limit": 5
  }
}
```

---

## Configuration

### Browser Settings
Edit `config/test_config.yaml`:
```yaml
browser:
  type: chromium          
  headless: false         
  slow_mo: 0             
  viewport:
    width: 1920
    height: 1080
  locale: en-US
  timezone: America/New_York
```

### Test Data
The framework uses **Data-Driven Testing** for E2E tests. Edit `config/test_data.json` to add/modify test scenarios:

```json
{
  "test_scenarios": [
    {
      "scenario_id": "TC001",
      "description": "Search for shoes under budget and verify cart total",
      "enabled": true,
      "test_data": {
        "search_query": "shoes",
        "max_price": 220,
        "items_limit": 5,
        "budget_per_item": 220
      },
      "expected_results": {
        "min_items_found": 1,
        "cart_total_within_budget": true
      }
    }
  ]
}
```

**To add a new test scenario:**
1. Copy an existing scenario block
2. Change `scenario_id` (e.g., "TC005")
3. Update `test_data` values (search_query, max_price, etc.)
4. Set `"enabled": true`
5. Run tests - pytest will automatically create a new test instance

---

## Reports

### HTML Report
After test execution, open:
```
reports/html_report.html
```

### Allure Report
Generate and view:
```bash
allure generate reports/allure-results -o reports/allure-report
allure open reports/allure-report
```

### Logs
Located in:
```
logs/test_YYYYMMDD_HHMMSS.log
```

### Screenshots
Failure screenshots saved to:
```
screenshots/
├── failures/              # Error screenshots
├── CartPage/             # Cart page screenshots
├── LoginPage/            # Login page screenshots
├── ProductPage/          # Product page screenshots
└── SearchPage/           # Search page screenshots
```

---

## Assumptions and Limitations

### Authentication
- **Guest Mode**: Tests run without login by default
- **Login Stub**: Login function implemented but not required for search/cart operations
- Uses eBay's guest checkout capability

### Currency
- **USD Only**: All prices in US Dollars ($)
- Locale set to `en-US` with timezone `America/New_York`

### Browser
- **Chromium Primary**: Tested with Chromium browser
- **Cross-browser**: Framework supports Firefox and WebKit (not fully tested)

### Network
- **Internet Required**: Tests interact with live eBay website
- **Rate Limiting**: eBay may throttle requests; tests include delays

### Test Data
- **Dynamic Content**: Product availability and prices change frequently
- **Search Results**: Tests may fail if no items found under specified price



## Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.13.5 | Programming language |
| Playwright | 1.57.0 | Browser automation |
| Pytest | 7.4.3 | Test framework |
| Allure | 2.13.2 | Test reporting |
| PyYAML | 6.0 | Configuration files |

---

## Usage Example

```python
from core.shopping_workflow import ShoppingWorkflow
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        locale='en-US'
    )
    page = context.new_page()
    
    workflow = ShoppingWorkflow(page)
    
    # Search for items
    urls = workflow.search_items_by_name_under_price(
        query="laptop",
        max_price=500.0,
        limit=5
    )
    print(f"Found {len(urls)} items")
    
    # Add to cart
    result = workflow.add_items_to_cart(urls)
    print(f"Added {result['added_count']} items")
    
    # Validate cart total
    passed, details = workflow.assert_cart_total_not_exceeds(
        budget_per_item=500.0,
        items_count=len(urls)
    )
    print(f"Budget validation: {'PASS' if passed else 'FAIL'}")
    print(f"Cart total: ${details['total']}")
    
    browser.close()
```

---

## Troubleshooting

### Playwright Not Found
```bash
playwright install chromium
```

### Import Errors
```bash
pip install -r requirements.txt
```

### Test Failures
1. Check internet connection
2. Verify eBay website accessibility
3. Review logs in `logs/` directory
4. Check screenshots in `screenshots/failures/`

### Slow Test Execution
- Enable headless mode: `headless: true` in config
- Reduce `slow_mo` value in config
- Decrease items count in test data






