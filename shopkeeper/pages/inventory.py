import streamlit as st
import pandas as pd
from db_utils import (get_all_products, search_products, add_product, update_product,
                      delete_product, update_stock, get_all_vendors, get_product_sales,
                      bulk_import, export_products_df)
from utils.exports import generate_inventory_excel

UNITS = ["pcs","kg","g","litre","ml","box","strip","bottle","packet","dozen","metre","set"]

def show(page_header, nav):
    page_header("Inventory", "Manage your products, stock levels and pricing")

    tab_list, tab_add, tab_import = st.tabs(["All Products", "Add Product", "Import / Export"])

    # ══════════════════════════════════════════════════════════════════════════
    with tab_list:
        c1, c2, c3 = st.columns([2, 1.2, 1])
        with c1:
            q = st.text_input("Search products", placeholder="Name, barcode or category...", label_visibility="collapsed")
        with c2:
            all_p = get_all_products()
            cats = ["All Categories"] + sorted(set(p["category"] for p in all_p if p["category"]))
            cat_f = st.selectbox("Category", cats, label_visibility="collapsed")
        with c3:
            low_only = st.checkbox("Low stock only")

        products = search_products(q) if q else all_p
        if cat_f != "All Categories":
            products = [p for p in products if p["category"] == cat_f]
        if low_only:
            products = [p for p in products if p["quantity"] <= p["reorder_level"]]

        st.caption(f"{len(products)} product(s) shown")
        st.divider()

        if not products:
            st.markdown('<div class="info-box">No products found. Add your first product in the "Add Product" tab.</div>', unsafe_allow_html=True)
        else:
            for p in products:
                today_s, week_s, month_s = get_product_sales(p["id"])
                is_low  = p["quantity"] <= p["reorder_level"]
                badge   = f'<span class="badge-red">Low Stock</span>' if is_low else f'<span class="badge-green">In Stock</span>'
                header  = f'{p["name"]} &nbsp; {badge}'

                with st.expander(p["name"] + (" — LOW STOCK" if is_low else "")):
                    m1, m2, m3, m4 = st.columns(4)
                    with m1: st.metric("In Stock",     f"{p['quantity']:.0f} {p['unit']}")
                    with m2: st.metric("Today Sold",   f"{today_s['units']:.0f}", f"Rs.{today_s['rev']:,.0f}")
                    with m3: st.metric("Week Sold",    f"{week_s['units']:.0f}",  f"Rs.{week_s['rev']:,.0f}")
                    with m4: st.metric("Month Sold",   f"{month_s['units']:.0f}", f"Rs.{month_s['rev']:,.0f}")

                    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                    d1, d2 = st.columns(2)
                    with d1:
                        st.markdown(f"""
                        <div style='font-size:12px;line-height:2;color:#666'>
                        <table style='width:100%;border-collapse:collapse'>
                        <tr><td style='color:#444;padding-right:12px'>Barcode / SKU</td><td style='color:#E8E8E8;font-family:monospace'>{p['barcode'] or '—'}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Category</td><td style='color:#E8E8E8'>{p['category'] or '—'}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Selling Price</td><td style='color:#E8E8E8'>Rs.{p['unit_price']:.2f}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Cost Price</td><td style='color:#E8E8E8'>Rs.{p['cost_price']:.2f}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Reorder At</td><td style='color:#E8E8E8'>{p['reorder_level']:.0f} {p['unit']}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Vendor</td><td style='color:#E8E8E8'>{p['vendor_name'] or '—'}</td></tr>
                        <tr><td style='color:#444;padding-right:12px'>Expiry</td><td style='color:#E8E8E8'>{p['expiry_date'] or '—'}</td></tr>
                        </table>
                        </div>
                        """, unsafe_allow_html=True)

                    with d2:
                        st.markdown("**Quick Stock Update**")
                        new_qty = st.number_input("New quantity", value=float(p["quantity"]),
                                                  min_value=0.0, step=1.0, key=f"sq_{p['id']}")
                        if st.button("Update Stock", key=f"su_{p['id']}", type="primary"):
                            update_stock(p["id"], new_qty)
                            st.success("Stock updated.")
                            st.rerun()

                        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
                        if st.session_state.user.get("role") == "admin":
                            ea, eb = st.columns(2)
                            with ea:
                                if st.button("Edit", key=f"ep_{p['id']}"):
                                    st.session_state.edit_pid = p["id"]
                                    st.rerun()
                            with eb:
                                if st.button("Delete", key=f"dp_{p['id']}"):
                                    delete_product(p["id"])
                                    st.success("Deleted.")
                                    st.rerun()

        # Edit form
        if st.session_state.get("edit_pid"):
            pid  = st.session_state.edit_pid
            prod = next((x for x in (get_all_products()) if x["id"] == pid), None)
            if prod:
                st.divider()
                st.markdown(f'<p class="section-header">Edit Product — {prod["name"]}</p>', unsafe_allow_html=True)
                _product_form(prod)

    # ══════════════════════════════════════════════════════════════════════════
    with tab_add:
        st.markdown('<p class="section-header">Add New Product</p>', unsafe_allow_html=True)
        _product_form(None)

    # ══════════════════════════════════════════════════════════════════════════
    with tab_import:
        left, right = st.columns(2)
        with left:
            st.markdown('<p class="section-header">Import from CSV</p>', unsafe_allow_html=True)
            st.markdown("""
            <div class="info-box">
            Required columns: <strong>name, quantity, unit_price</strong><br>
            Optional: barcode, category, unit, cost_price, reorder_level, description
            </div>
            """, unsafe_allow_html=True)

            template = pd.DataFrame([{
                "name":"Sample Product","barcode":"1234567890",
                "category":"General","quantity":100,"unit":"pcs",
                "unit_price":50.0,"cost_price":35.0,"reorder_level":10,"description":""
            }])
            st.download_button("Download Template CSV", template.to_csv(index=False),
                               "template.csv", "text/csv", use_container_width=True)

            uploaded = st.file_uploader("Upload CSV", type=["csv"])
            if uploaded:
                try:
                    df = pd.read_csv(uploaded)
                    st.dataframe(df.head(), use_container_width=True)
                    if st.button("Import Now", type="primary"):
                        ok, errors = bulk_import(df)
                        st.success(f"Imported {ok} products.")
                        if errors:
                            st.warning(f"Skipped {len(errors)} rows:")
                            for e in errors[:5]: st.caption(e)
                        st.rerun()
                except Exception as e:
                    st.error(str(e))

        with right:
            st.markdown('<p class="section-header">Export Data</p>', unsafe_allow_html=True)
            df_exp = export_products_df()
            if not df_exp.empty:
                user = st.session_state.user
                c1, c2 = st.columns(2)
                with c1:
                    st.download_button("Export CSV",
                                       df_exp.to_csv(index=False),
                                       "inventory.csv", "text/csv",
                                       use_container_width=True)
                with c2:
                    xls = generate_inventory_excel(df_exp, user["shop_name"])
                    st.download_button("Export Excel (.xlsx)",
                                       xls, "inventory.xlsx",
                                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                       use_container_width=True, type="primary")
            else:
                st.info("No products to export.")


def _product_form(existing=None):
    vendors   = get_all_vendors()
    vmap      = {v["name"]: v["id"] for v in vendors}
    vnames    = ["(None)"] + list(vmap.keys())
    is_edit   = existing is not None
    pid       = existing["id"] if is_edit else None

    with st.form(key=f"pf_{pid or 'new'}"):
        c1, c2 = st.columns(2)
        with c1:
            name     = st.text_input("Product Name *",  value=existing["name"] if is_edit else "")
            barcode  = st.text_input("Barcode / SKU",
                                     value=existing["barcode"] or "" if is_edit else "",
                                     help="Type the barcode number from the product. Leave blank if none.")
            category = st.text_input("Category",        value=existing["category"] or "" if is_edit else "General")
            idx_unit = UNITS.index(existing["unit"]) if is_edit and existing["unit"] in UNITS else 0
            unit     = st.selectbox("Unit", UNITS, index=idx_unit)
        with c2:
            quantity      = st.number_input("Quantity *",       value=float(existing["quantity"])      if is_edit else 0.0, min_value=0.0, step=1.0)
            unit_price    = st.number_input("Selling Price (Rs.) *", value=float(existing["unit_price"])    if is_edit else 0.0, min_value=0.0, step=0.5)
            cost_price    = st.number_input("Cost Price (Rs.)",  value=float(existing["cost_price"])    if is_edit else 0.0, min_value=0.0, step=0.5)
            reorder_level = st.number_input("Reorder Alert At",  value=float(existing["reorder_level"]) if is_edit else 5.0, min_value=0.0, step=1.0)

        c3, c4 = st.columns(2)
        with c3:
            cur_vendor = existing.get("vendor_name") or "(None)" if is_edit else "(None)"
            if cur_vendor not in vnames: cur_vendor = "(None)"
            vendor_sel = st.selectbox("Vendor", vnames, index=vnames.index(cur_vendor))
        with c4:
            expiry = st.text_input("Expiry Date (YYYY-MM-DD)",
                                   value=existing["expiry_date"] or "" if is_edit else "")

        description = st.text_area("Notes", value=existing["description"] or "" if is_edit else "", height=68)
        vendor_id   = vmap.get(vendor_sel) if vendor_sel != "(None)" else None

        submitted = st.form_submit_button("Update Product" if is_edit else "Add Product",
                                          type="primary", use_container_width=True)
        if submitted:
            if not name:
                st.error("Product name is required.")
            else:
                if is_edit:
                    ok, msg = update_product(pid, name, barcode, category, quantity, unit,
                                             unit_price, cost_price, reorder_level, vendor_id, expiry, description)
                else:
                    ok, msg = add_product(name, barcode, category, quantity, unit,
                                          unit_price, cost_price, reorder_level, vendor_id, expiry, description)
                if ok:
                    st.success(msg)
                    if is_edit: st.session_state.edit_pid = None
                    st.rerun()
                else:
                    st.error(msg)
