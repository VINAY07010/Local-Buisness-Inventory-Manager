"""
utils/
------
Shared utilities used across all pages.

Modules
-------
styles      - GLOBAL_CSS string injected by app.py on every render.
              Contains the full dark-gold design system: colours, typography,
              sidebar styling, metric cards, tabs, expanders, inputs, buttons,
              custom component classes (.section-header, .alert-low, .badge-*,
              .vendor-card, etc.) and responsive/mobile overrides.

exports     - File generation helpers (no Streamlit imports — pure Python).
              Functions:
                generate_bill_excel(cart_items, shop_name, owner_name, bill_number)
                    -> bytes  (.xlsx invoice)
                generate_bill_pdf(cart_items, shop_name, owner_name, bill_number)
                    -> bytes | None  (.pdf invoice, None if reportlab missing)
                generate_sales_excel(sales_df, shop_name, period_label)
                    -> bytes  (.xlsx sales report)
                generate_sales_pdf(sales_df, shop_name, period_label)
                    -> bytes | None  (.pdf sales report)
                generate_inventory_excel(products_df, shop_name)
                    -> bytes  (.xlsx inventory report)

              All Excel files use openpyxl with the app dark-gold palette.
              All PDF files use reportlab with matching dark backgrounds.
              Low-stock rows in inventory export are highlighted in amber.

Usage
-----
    from utils.styles  import GLOBAL_CSS
    from utils.exports import generate_bill_excel, generate_bill_pdf
"""

from utils.styles  import GLOBAL_CSS
from utils.exports import (
    generate_bill_excel,
    generate_bill_pdf,
    generate_sales_excel,
    generate_sales_pdf,
    generate_inventory_excel,
)

__all__ = [
    "GLOBAL_CSS",
    "generate_bill_excel",
    "generate_bill_pdf",
    "generate_sales_excel",
    "generate_sales_pdf",
    "generate_inventory_excel",
]
