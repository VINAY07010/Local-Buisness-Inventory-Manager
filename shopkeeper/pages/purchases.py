import streamlit as st
import pandas as pd
from db_utils import get_all_vendors, get_all_products, add_purchase, get_purchases, get_low_stock

def show(page_header, nav):
    page_header("Purchase Orders", "Record stock received from vendors — auto-updates inventory")

    tab_new, tab_history = st.tabs(["Receive Stock", "Order History"])

    with tab_new:
        low = get_low_stock()
        if low:
            st.markdown('<p class="section-header">Items Needing Restock</p>', unsafe_allow_html=True)
            cols = st.columns(min(len(low), 4))
            for i, item in enumerate(low[:4]):
                with cols[i]:
                    st.markdown(f"""
                    <div class="alert-low">
                        <strong>{item['name']}</strong><br>
                        Stock: {item['quantity']:.0f} {item['unit']}<br>
                        <span style='font-size:11px;color:#888'>
                            Vendor: {item['vendor_name'] or 'Not set'}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
            st.divider()

        vendors  = get_all_vendors()
        products = get_all_products()

        if not vendors:
            st.markdown('<div class="info-box">Add vendors first before creating purchase orders.</div>', unsafe_allow_html=True)
            if st.button("Go to Vendors", type="primary"):
                nav("vendors")
            return

        with st.form("purchase_form"):
            c1, c2 = st.columns(2)
            with c1:
                vmap = {v["name"]: v["id"] for v in vendors}
                vendor_sel = st.selectbox("Vendor / Supplier *", list(vmap.keys()))
                pmap = {p["name"]: p for p in products}
                product_sel = st.selectbox("Product *", list(pmap.keys()))
            with c2:
                quantity   = st.number_input("Quantity Received *", min_value=0.01, value=1.0, step=1.0)
                cost_price = st.number_input("Cost Price per unit (Rs.)", min_value=0.0, value=0.0, step=0.5)

            submitted = st.form_submit_button("Receive Stock", type="primary", use_container_width=True)
            if submitted:
                vendor_id = vmap[vendor_sel]
                product   = pmap[product_sel]
                add_purchase(vendor_id, product["id"], product["name"], quantity, cost_price)
                st.success(f"Received {quantity:.0f} x {product['name']} from {vendor_sel}. Inventory updated.")
                st.rerun()

    with tab_history:
        days = st.selectbox("Period", [7, 30, 90],
                            format_func=lambda x: f"Last {x} days")
        orders = get_purchases(days)
        if orders:
            df = pd.DataFrame(orders)[["ordered_at","product_name","vendor_name","quantity","cost_price","total_cost"]]
            df.columns = ["Date","Product","Vendor","Qty","Cost/unit","Total Cost"]
            st.dataframe(df, use_container_width=True, height=400)
            st.download_button("Export CSV", df.to_csv(index=False),
                               "purchases.csv", "text/csv")
        else:
            st.info("No purchase orders in this period.")
