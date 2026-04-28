import streamlit as st
from db_utils import get_low_stock, get_sales_summary, get_top_products, get_daily_chart

def show(page_header, nav):
    user = st.session_state.user
    page_header("Dashboard", f"Welcome back, {user['owner_name']} — {user['shop_name']}")

    today, week, month = get_sales_summary()
    low = get_low_stock()

    # ── Metrics ───────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Today's Sales",  f"Rs.{today['rev']:,.0f}", f"{int(today['units'])} items")
    with c2: st.metric("This Week",      f"Rs.{week['rev']:,.0f}",  f"{int(week['units'])} items")
    with c3: st.metric("This Month",     f"Rs.{month['rev']:,.0f}", f"{int(month['units'])} items")
    with c4: st.metric("Low Stock Items", str(len(low)), "need reorder", delta_color="inverse")

    st.divider()

    # ── Low stock alerts ──────────────────────────────────────────────────────
    if low:
        st.markdown('<p class="section-header">Low Stock Alerts</p>', unsafe_allow_html=True)
        cols = st.columns(min(len(low), 4))
        for i, item in enumerate(low[:8]):
            with cols[i % 4]:
                st.markdown(f"""
                <div class="alert-low">
                    <strong>{item['name']}</strong><br>
                    Stock: <strong>{item['quantity']:.0f} {item['unit']}</strong>
                    &nbsp;&nbsp;/&nbsp;&nbsp;Reorder at: {item['reorder_level']:.0f}<br>
                    <span style="font-size:11px;color:#888">
                        Vendor: {item['vendor_name'] or 'Not set'}
                    </span>
                </div>
                """, unsafe_allow_html=True)
        if len(low) > 8:
            st.caption(f"...and {len(low)-8} more. Check Inventory page.")
        st.divider()

    # ── Quick actions ─────────────────────────────────────────────────────────
    st.markdown('<p class="section-header">Quick Actions</p>', unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("Add New Product",    use_container_width=True, type="primary", key="qa1"):
            nav("inventory")
    with q2:
        if st.button("Record a Sale",      use_container_width=True, type="primary", key="qa2"):
            nav("sales")
    with q3:
        if st.button("View Inventory",     use_container_width=True, key="qa3"):
            nav("inventory")
    with q4:
        if st.button("View Reports",       use_container_width=True, key="qa4"):
            nav("reports")

    st.divider()

    # ── Charts ────────────────────────────────────────────────────────────────
    left, right = st.columns([1.4, 1])

    with left:
        st.markdown('<p class="section-header">Sales — Last 7 Days</p>', unsafe_allow_html=True)
        df = get_daily_chart(7)
        if not df.empty:
            df = df.rename(columns={"date": "Date", "revenue": "Revenue (Rs.)"})
            st.bar_chart(df.set_index("Date")["Revenue (Rs.)"], use_container_width=True, color="#C9A84C")
        else:
            st.markdown('<div class="info-box">No sales yet. Start recording sales to see charts.</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<p class="section-header">Top Sellers — This Month</p>', unsafe_allow_html=True)
        top = get_top_products(days=30, n=6)
        if top:
            max_rev = top[0]["revenue"] if top else 1
            for item in top:
                pct = item["revenue"] / max_rev if max_rev else 0
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.markdown(f"<span style='font-size:13px;font-weight:600;color:#E8E8E8'>{item['product_name']}</span>", unsafe_allow_html=True)
                    st.progress(pct)
                with col_b:
                    st.markdown(f"<div style='padding-top:4px;font-size:12px;color:#888;text-align:right'>Rs.{item['revenue']:,.0f}</div>", unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-box">No sales data yet.</div>', unsafe_allow_html=True)
