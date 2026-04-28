"""
pages/
------
This package contains one module per application screen.
Each module exposes a single  show(page_header, nav)  function that
Streamlit calls when routing to that page.

Modules
-------
dashboard   - KPI metrics, low-stock alerts, weekly chart, top-sellers
inventory   - Product list, CRUD forms, CSV import/export
sales       - Cart-based sale entry, bill generation
bills       - History of all past bills with re-download
vendors     - Supplier contacts and linked products
purchases   - Receive stock from vendors (updates inventory)
reports     - Analytics charts, low-stock report, Excel/PDF exports

Navigation contract
-------------------
Every show() receives two callables from app.py:
  page_header(title, subtitle)  - renders the top banner
  nav(page_key)                 - sets session_state.page + calls st.rerun()

Routing is centralised in app.py; pages never import each other and
never call st.rerun() themselves except through nav().
"""

from pages.dashboard  import show as dashboard
from pages.inventory  import show as inventory
from pages.sales      import show as sales
from pages.bills      import show as bills
from pages.vendors    import show as vendors
from pages.purchases  import show as purchases
from pages.reports    import show as reports

# Ordered list used by app.py for sidebar and breadcrumb history
PAGE_ORDER = [
    ("dashboard", "Dashboard"),
    ("inventory", "Inventory"),
    ("sales",     "Record Sale"),
    ("bills",     "Bills"),
    ("vendors",   "Vendors"),
    ("purchases", "Purchase Orders"),
    ("reports",   "Reports"),
]

# Human-readable titles — used in breadcrumbs and back-button labels
PAGE_TITLES = {key: title for key, title in PAGE_ORDER}

__all__ = [
    "dashboard", "inventory", "sales", "bills",
    "vendors", "purchases", "reports",
    "PAGE_ORDER", "PAGE_TITLES",
]
