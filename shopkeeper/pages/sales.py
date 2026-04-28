import streamlit as st
import datetime
from db_utils import search_products, get_all_products, record_sale
from utils.exports import generate_bill_excel, generate_bill_pdf

def show(page_header, nav):
    page_header("Record Sale", "Search products, build your cart and confirm the sale")

    if "cart" not in st.session_state or st.session_state.cart is None:
        st.session_state.cart = []

    # ── Last bill download prompt ─────────────────────────────────────────────
    if st.session_state.get("last_bill"):
        bill_data, bill_name, bill_pdf, pdf_name, bill_total = st.session_state.last_bill
        st.markdown(f"""
        <div class="success-box">
            Sale confirmed. Total: <strong>Rs.{bill_total:.2f}</strong>
            &nbsp;&nbsp; Download your bill below.
        </div>
        """, unsafe_allow_html=True)
        dl1, dl2, dl3 = st.columns([1, 1, 2])
        with dl1:
            st.download_button("Download Bill (Excel)", data=bill_data, file_name=bill_name,
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               use_container_width=True, type="primary")
        with dl2:
            if bill_pdf:
                st.download_button("Download Bill (PDF)", data=bill_pdf, file_name=pdf_name,
                                   mime="application/pdf", use_container_width=True, type="primary")
        with dl3:
            if st.button("Start New Sale", use_container_width=True):
                st.session_state.last_bill = None
                st.rerun()
        st.divider()

    # ── Add items ─────────────────────────────────────────────────────────────
    st.markdown('<p class="section-header">Add Items to Cart</p>', unsafe_allow_html=True)
    col_s, col_b = st.columns([2, 1])
    with col_s:
        search_q = st.text_input("Search by product name", placeholder="Start typing...", key="sale_search")
    with col_b:
        bc_input = st.text_input("Or enter barcode / SKU", placeholder="Type barcode here", key="sale_bc")

    if search_q:
        results = search_products(search_q)
        if results:
            for p in results[:8]:
                ok_stock = p["quantity"] > p["reorder_level"]
                sc = "#22C55E" if ok_stock else "#EF4444"
                c1, c2, c3, c4 = st.columns([3, 1, 1.4, 0.8])
                with c1: st.markdown(f"<span style='font-size:13px;font-weight:600;color:#E8E8E8'>{p['name']}</span><span style='font-size:11px;color:#444;margin-left:8px'>{p['category'] or ''}</span>", unsafe_allow_html=True)
                with c2: st.markdown(f"<span style='font-size:13px;color:#E8E8E8'>Rs.{p['unit_price']:.2f}</span>", unsafe_allow_html=True)
                with c3: st.markdown(f"<span style='font-size:12px;color:{sc}'>{p['quantity']:.0f} {p['unit']}</span>", unsafe_allow_html=True)
                with c4:
                    if st.button("Add", key=f"add_{p['id']}", type="primary"):
                        _add_to_cart(p)
        else:
            st.caption("No products found.")

    if bc_input.strip():
        from db_utils import search_products as sp
        matches = [p for p in get_all_products() if p.get("barcode","") == bc_input.strip()]
        if matches:
            p = matches[0]
            st.success(f"Found: {p['name']} — Rs.{p['unit_price']:.2f}")
            if st.button("Add to cart", key=f"add_bc_{p['id']}", type="primary"):
                _add_to_cart(p)
        elif bc_input.strip():
            st.warning(f"Barcode '{bc_input}' not found in inventory.")

    st.divider()

    # ── Cart ──────────────────────────────────────────────────────────────────
    st.markdown('<p class="section-header">Cart</p>', unsafe_allow_html=True)

    if not st.session_state.cart:
        st.markdown('<div class="info-box">Cart is empty. Search above and add products.</div>', unsafe_allow_html=True)
    else:
        to_remove = []
        total = 0

        hc = st.columns([3, 1, 1.4, 1.4, 0.6])
        for lbl, col in zip(["PRODUCT","QTY","PRICE (Rs.)","SUBTOTAL",""], hc):
            col.markdown(f"<span style='font-size:10px;font-weight:700;color:#444;letter-spacing:0.08em'>{lbl}</span>", unsafe_allow_html=True)

        for i, item in enumerate(st.session_state.cart):
            c1, c2, c3, c4, c5 = st.columns([3, 1, 1.4, 1.4, 0.6])
            with c1:
                st.markdown(f"<span style='font-size:13px;font-weight:600;color:#E8E8E8'>{item['product_name']}</span>", unsafe_allow_html=True)
            with c2:
                nq = st.number_input("", value=float(item["quantity"]), min_value=0.01, step=1.0,
                                     label_visibility="collapsed", key=f"cq_{i}")
                st.session_state.cart[i]["quantity"] = nq
            with c3:
                np_ = st.number_input("", value=float(item["unit_price"]), min_value=0.01, step=0.5,
                                      label_visibility="collapsed", key=f"cp_{i}")
                st.session_state.cart[i]["unit_price"] = np_
            with c4:
                sub = nq * np_; total += sub
                st.markdown(f"<span style='font-size:13px;font-weight:700;color:#E8E8E8'>Rs.{sub:.2f}</span>", unsafe_allow_html=True)
            with c5:
                if st.button("X", key=f"rm_{i}"):
                    to_remove.append(i)

        for idx in reversed(to_remove):
            st.session_state.cart.pop(idx)
        if to_remove:
            st.rerun()

        st.divider()

        t1, t2, t3, t4 = st.columns([2, 1.2, 1.2, 1.2])
        with t2:
            st.markdown(f"""
            <div style="background:#1C1400;border:1px solid #3A2C00;border-radius:10px;
                        padding:14px 16px;text-align:center">
                <div style="font-size:11px;color:#888;text-transform:uppercase;
                            letter-spacing:0.08em;margin-bottom:4px">Total Amount</div>
                <div style="font-size:26px;font-weight:800;color:#C9A84C">
                    Rs.{total:.2f}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with t3:
            if st.button("Confirm & Generate Bill", type="primary", use_container_width=True, key="confirm_sale"):
                _confirm_sale(total)
        with t4:
            if st.button("Clear Cart", use_container_width=True, key="clear_cart"):
                st.session_state.cart = []
                st.rerun()

        st.caption("Bill will be ready to download (Excel + PDF) after confirming.")


def _add_to_cart(p):
    for item in st.session_state.cart:
        if item["product_id"] == p["id"]:
            item["quantity"] += 1
            st.rerun()
            return
    st.session_state.cart.append({
        "product_id":   p["id"],
        "product_name": p["name"],
        "quantity":     1.0,
        "unit_price":   float(p["unit_price"])
    })
    st.rerun()


def _confirm_sale(total):
    cart = st.session_state.cart
    bill_no = f"BILL-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    ok, msg = record_sale(cart, bill_no)
    if ok:
        user = st.session_state.user
        items_for_bill = [dict(item) for item in cart]
        for item in items_for_bill:
            item["total"] = item["quantity"] * item["unit_price"]

        xls = generate_bill_excel(items_for_bill, user["shop_name"], user["owner_name"], bill_no)
        pdf = generate_bill_pdf(items_for_bill, user["shop_name"], user["owner_name"], bill_no)

        st.session_state.last_bill = (
            xls, f"{bill_no}.xlsx",
            pdf, f"{bill_no}.pdf",
            total
        )
        st.session_state.cart = []
        st.rerun()
    else:
        st.error(msg)
