# eBay Automation - Test Project

## 📋 סקירה
פרויקט אוטומציה לבדיקת תהליך קנייה ב-eBay עם Python + Playwright

---

## 🎯 4 הפונקציות המרכזיות ✅

כל הפונקציות נמצאות ב: **`core/shopping_workflow.py`**

### 1. `authenticate()` - הזדהות ✅
```python
def authenticate(email: str, password: str) -> bool:
    """התחברות לאתר eBay"""
```
📁 **קוד:** [pages/login_page.py](pages/login_page.py)

### 2. `search_items_by_name_under_price()` - חיפוש עם תנאי מחיר ✅
```python
def search_items_by_name_under_price(query: str, max_price: float, limit: int) -> List[str]:
    """חיפוש פריטים לפי שם ומחיר מקסימלי, מחזיר רשימת URLs"""
```
📁 **קוד:** [core/search_manager.py](core/search_manager.py)

### 3. `add_items_to_cart()` - הוספה לעגלה ✅
```python
def add_items_to_cart(urls: List[str]) -> Dict:
    """הוספת פריטים מרשימת URLs לעגלה"""
```
📁 **קוד:** [core/cart_manager.py](core/cart_manager.py)

### 4. `assert_cart_total_not_exceeds()` - בדיקת סכום ✅
```python
def assert_cart_total_not_exceeds(budget_per_item: float, items_count: int) -> Tuple[bool, Dict]:
    """בודק שסכום העגלה לא עובר את התקציב"""
```
📁 **קוד:** [core/cart_manager.py](core/cart_manager.py)

---

## 🏗️ מבנה הפרויקט

```
ness_project/
├── config/                      # הגדרות ונתוני טסטים
│   ├── test_config.yaml         # הגדרות דפדפן
│   └── test_data.json           # תרחישי טסט
│
├── pages/                       # Page Object Model
│   ├── base_page.py             # מחלקת בסיס
│   ├── login_page.py            # 1️⃣ authenticate()
│   ├── search_page.py           # עזר לחיפוש
│   ├── product_page.py          # עזר לדף מוצר
│   └── cart_page.py             # עזר לעגלה
│
├── core/                        # 🎯 4 הפונקציות המרכזיות
│   ├── search_manager.py        # 2️⃣ search_items_by_name_under_price()
│   ├── cart_manager.py          # 3️⃣ add_items_to_cart()
│   │                            # 4️⃣ assert_cart_total_not_exceeds()
│   └── shopping_workflow.py     # מנהל כללי + 1️⃣ authenticate()
│
├── utils/                       # כלי עזר
│   ├── data_reader.py           # קריאת JSON/CSV/YAML
│   ├── logger_config.py         # לוגים
│   └── decorators.py            # טיפול בשגיאות
│
└── tests/                       # טסטים
    ├── conftest.py              # הגדרות pytest
    └── test_shopping_flow.py    # 9 טסטים
```

---

## 🚀 הרצת הפרויקט

### 1️⃣ הרצת כל הטסטים (9 טסטים)
```bash
C:\Users\liors\Desktop\ness_project\.venv\Scripts\python.exe -m pytest tests\ -v
```

### 2️⃣ הרצת smoke tests (בדיקה מהירה)
```bash
C:\Users\liors\Desktop\ness_project\.venv\Scripts\python.exe -m pytest tests\test_shopping_flow.py::TestSmokeTests -v
```

### 3️⃣ הרצה עם דוח Allure
```bash
C:\Users\liors\Desktop\ness_project\.venv\Scripts\python.exe -m pytest tests\ --alluredir=reports/allure-results
allure serve reports/allure-results
```

---

## ⚙️ הגדרות

### דפדפן: `config/test_config.yaml`
```yaml
browser:
  type: chromium       # chromium, firefox, webkit
  headless: true       # false = רואים את הדפדפן
  slow_mo: 0          # מילישניות השהייה בין פעולות
```

### נתוני טסט: `config/test_data.json`
```json
{
  "test_scenarios": [
    {
      "scenario_id": "TC001",
      "search_query": "laptop",
      "max_price": 500,
      "items_count": 3,
      "cart_max_total": 1500
    }
  ]
}
```

---

## 🎨 עקרונות עיצוב שמיושמים

- ✅ **OOP** - כל המחלקות מודולריות ושימושיות חוזרות
- ✅ **POM (Page Object Model)** - כל עמוד = מחלקה נפרדת
- ✅ **SOLID Principles**:
  - Single Responsibility
  - Open/Closed
  - Liskov Substitution
  - Interface Segregation
  - Dependency Inversion
- ✅ **Design Patterns**:
  - **Singleton** - Configuration
  - **Strategy** - DataReader (JSON/CSV/YAML)
  - **Facade** - ShoppingWorkflow
  - **Decorator** - Error handling
- ✅ **Data-Driven** - נתונים מ-JSON

---

## 🛠️ טכנולוגיות

- **Python 3.13**
- **Playwright** - אוטומציה של דפדפן
- **Pytest** - ריצת טסטים
- **Allure** - דוחות יפים

---

## 📝 דוגמת שימוש

```python
from core.shopping_workflow import ShoppingWorkflow
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    workflow = ShoppingWorkflow(page)
    
    # 1️⃣ התחברות (אופציונלי)
    workflow.authenticate("user@email.com", "password")
    
    # 2️⃣ חיפוש פריטים עד 500$
    urls = workflow.search_items_by_name_under_price("laptop", 500, 3)
    print(f"נמצאו {len(urls)} מוצרים")
    
    # 3️⃣ הוספה לעגלה
    result = workflow.add_items_to_cart(urls)
    print(f"הוספו {result['added_count']} מוצרים")
    
    # 4️⃣ בדיקת סכום
    passed, details = workflow.assert_cart_total_not_exceeds(500, 3)
    print(f"תקציב עומד בתנאים: {passed}")
    
    browser.close()
```

---

## 📊 הטסטים בפרויקט

יש 9 טסטים מוכנים ב-[tests/test_shopping_flow.py](tests/test_shopping_flow.py):

1. **TestShoppingFlow** (3 טסטים)
   - TC001, TC002, TC004 - תרחישי קנייה מלאים

2. **TestSearchFunctionality** (2 טסטים)
   - test_search_items_under_price
   - test_search_with_no_results

3. **TestCartOperations** (2 טסטים)
   - test_add_items_to_cart
   - test_cart_total_validation

4. **TestSmokeTests** (2 טסטים)
   - test_ebay_homepage_loads
   - test_search_box_exists

---

## 🔍 איפה המימוש של כל דרישה?

| דרישה | קובץ | שורה |
|-------|------|------|
| **הזדהות** | `pages/login_page.py` | שורה 31 (פונקציה `login`) |
| **חיפוש עם מחיר** | `core/search_manager.py` | שורה 31 (פונקציה `search_items_by_name_under_price`) |
| **הוספה לעגלה** | `core/cart_manager.py` | שורה 30 (פונקציה `add_items_to_cart`) |
| **בדיקת סכום** | `core/cart_manager.py` | שורה 123 (פונקציה `assert_cart_total_not_exceeds`) |

---

## ✅ מה כבר עובד?

- ✅ כל 4 הפונקציות מיושמות ועובדות
- ✅ 9 טסטים מוכנים
- ✅ OOP + POM + SOLID + Design Patterns
- ✅ Data-Driven מ-JSON
- ✅ Allure Reports
- ✅ הכל מותקן ורץ

**הפרויקט מוכן לשימוש!** 🎉
