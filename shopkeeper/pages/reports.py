import streamlit as st
import pandas as pd
from db_utils import (get_daily_chart, get_top_products, get_sales_summary,
                      get_sales_export, export_products_df, get_all_products)
from utils.exports import (generate_sales_excel, generate_sales_pdf,
                           generate_inventory_excel)

def show(page_header, nav):
    page_header("Reports", "Sales analytics and inventory reports")

    period = st.radio("Period", ["Today", "Last 7 days", "Last 30 days", "Last 90 days"],
                      horizontal=True)
    days_map = {"Today": 1, "Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90}
    days = days_map[period]

    today_s, week_s, month_s = get_sales_summary()
    products = get_all_products()
    low      = [p for p in products if p["quantity"] <= p["reorder_level"]]

    st.divider()

    # ── Metrics ───────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Today Revenue",  f"Rs.{today_s['rev']:,.0f}", f"{int(today_s['units'])} items")
    with c2: st.metric("This Week",      f"Rs.{week_s['rev']:,.0f}",  f"{int(week_s['units'])} items")
    with c3: st.metric("This Month",     f"Rs.{month_s['rev']:,.0f}", f"{int(month_s['units'])} items")
    with c4: st.metric("Low Stock Items", len(low), "need reorder", delta_color="inverse")

    st.divider()

    # ── Daily chart ───────────────────────────────────────────────────────────
    st.markdown(f'<p class="section-header">Daily Sales — {period}</p>', unsafe_allow_html=True)
    df_chart = get_daily_chart(days)
    if not df_chart.empty:
        df_chart = df_chart.rename(columns={"date": "Date", "revenue": "Revenue (Rs.)"})
        tab_rev, tab_units = st.tabs(["Revenue", "Units Sold"])
        with tab_rev:
            st.bar_chart(df_chart.set_index("Date")["Revenue (Rs.)"],
                         use_container_width=True, color="#C9A84C")
        with tab_units:
            st.bar_chart(df_chart.set_index("Date")["units"],
                         use_container_width=True, color="#3B82F6")
        st.dataframe(df_chart, use_container_width=True, hide_index=True)
    else:
        st.markdown('<div class="info-box">No sales data for this period.</div>', unsafe_allow_html=True)

    st.divider()

    # ── Top products + inventory value ────────────────────────────────────────
    left, right = st.columns(2)
    with left:
        st.markdown(f'<p class="section-header">Top Products — {period}</p>', unsafe_allow_html=True)
        top = get_top_products(days=days, n=10)
        if top:
            df_top = pd.DataFrame(top)
            df_top.columns = ["Product", "Units Sold", "Revenue (Rs.)"]
            df_top["Revenue (Rs.)"] = df_top["Revenue (Rs.)"].round(2)
            st.dataframe(df_top, use_container_width=True, hide_index=True)
            st.bar_chart(df_top.set_index("Product")["Revenue (Rs.)"],
                         use_container_width=True, color="#C9A84C")
        else:
            st.info("No sales data.")

    with right:
        st.markdown('<p class="section-header">Inventory Value</p>', unsafe_allow_html=True)
        if products:
            total_val  = sum(p["quantity"] * p["unit_price"]  for p in products)
            total_cost = sum(p["quantity"] * p["cost_price"]   for p in products)
            st.metric("Stock Value (sell price)", f"Rs.{total_val:,.0f}")
            st.metric("Stock Cost",               f"Rs.{total_cost:,.0f}")
            if total_cost > 0:
                margin = (total_val - total_cost) / total_cost * 100
                st.metric("Potential Margin", f"{margin:.1f}%")

            cat_data = {}
            for p in products:
                cat = p["category"] or "Other"
                cat_data[cat] = cat_data.get(cat, 0) + p["quantity"] * p["unit_price"]
            if cat_data:
                df_cat = pd.DataFrame(list(cat_data.items()), columns=["Category","Value"])
                st.bar_chart(df_cat.set_index("Category")["Value"],
                             use_container_width=True, color="#C9A84C")

    st.divider()

    # ── Low stock table ───────────────────────────────────────────────────────
    st.markdown('<p class="section-header">Low Stock Report</p>', unsafe_allow_html=True)
    if low:
        df_low = pd.DataFrame(low)[["name","category","quantity","unit","reorder_level","vendor_name"]]
        df_low.columns = ["Product","Category","Stock","Unit","Reorder At","Vendor"]
        st.dataframe(df_low, use_container_width=True, hide_index=True)
    else:
        st.markdown('<div class="success-box">All products are adequately stocked.</div>', unsafe_allow_html=True)

    st.divider()

    # ── Export buttons ────────────────────────────────────────────────────────
    st.markdown('<p class="section-header">Export Reports</p>', unsafe_allow_html=True)
    user     = st.session_state.user
    sales_df = get_sales_export(days)
    inv_df   = export_products_df()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if not sales_df.empty:
            st.download_button(
                "Sales Report (Excel)",
                data=generate_sales_excel(sales_df, user["shop_name"], period),
                file_name=f"sales_{period.replace(' ','_')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True, type="primary"
            )
        else:
            st.button("Sales Report (Excel)", disabled=True, use_container_width=True)
    with c2:
        if not sales_df.empty:
            pdf = generate_sales_pdf(sales_df, user["shop_name"], period)
            if pdf:
                st.download_button("Sales Report (PDF)", data=pdf,
                                   file_name=f"sales_{period.replace(' ','_')}.pdf",
                                   mime="application/pdf",
                                   use_container_width=True, type="primary")
        else:
            st.button("Sales Report (PDF)", disabled=True, use_container_width=True)
    with c3:
        if not inv_df.empty:
            st.download_button(
                "Inventory (Excel)",
                data=generate_inventory_excel(inv_df, user["shop_name"]),
                file_name="inventory.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    with c4:
        if not sales_df.empty:
            st.download_button("Sales CSV", sales_df.to_csv(index=False),
                               f"sales_{days}d.csv", "text/csv", use_container_width=True)

    st.caption("Excel and PDF files open directly in Microsoft Excel, Google Sheets, Adobe Reader, etc.")
