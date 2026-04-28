import streamlit as st
from db_utils import get_bills, get_bill_items
from utils.exports import generate_bill_excel, generate_bill_pdf

def show(page_header, nav):
    page_header("Bills", "View and re-download all past bills")

    days = st.selectbox("Show bills from", [7, 30, 90, 365],
                        format_func=lambda x: f"Last {x} days",
                        label_visibility="collapsed")
    bills = get_bills(days)
    st.caption(f"{len(bills)} bill(s) found")
    st.divider()

    if not bills:
        st.markdown('<div class="info-box">No bills in this period. Record a sale to generate a bill.</div>',
                    unsafe_allow_html=True)
        if st.button("Go to Record Sale", type="primary"):
            nav("sales")
        return

    for bill in bills:
        bill_no = bill["bill_number"] or "—"
        with st.expander(f"{bill_no}  —  Rs.{bill['total']:.2f}  —  {bill['sold_at'][:16]}  —  {bill['line_count']} item(s)"):
            items = get_bill_items(bill_no)

            # Items table
            hc = st.columns([3, 1, 1.4, 1.4])
            for lbl, col in zip(["PRODUCT","QTY","PRICE","AMOUNT"], hc):
                col.markdown(f"<span style='font-size:10px;font-weight:700;color:#444;letter-spacing:0.08em'>{lbl}</span>", unsafe_allow_html=True)

            for item in items:
                c1, c2, c3, c4 = st.columns([3, 1, 1.4, 1.4])
                with c1: st.write(item["product_name"])
                with c2: st.write(f"{item['quantity']:.0f}")
                with c3: st.write(f"Rs.{item['unit_price']:.2f}")
                with c4: st.markdown(f"<strong>Rs.{item['total']:.2f}</strong>", unsafe_allow_html=True)

            st.divider()
            st.markdown(f"""
            <div style='text-align:right;font-size:15px;font-weight:700;
                        color:#C9A84C;padding:4px 0'>
                Total: Rs.{bill['total']:.2f}
            </div>
            """, unsafe_allow_html=True)

            user = st.session_state.user
            items_for_bill = [{"product_name": i["product_name"], "quantity": i["quantity"],
                                "unit_price": i["unit_price"], "total": i["total"]} for i in items]

            da, db = st.columns(2)
            with da:
                xls = generate_bill_excel(items_for_bill, user["shop_name"],
                                          user["owner_name"], bill_no)
                st.download_button("Download Bill (Excel)", data=xls,
                                   file_name=f"{bill_no}.xlsx",
                                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                   use_container_width=True, type="primary",
                                   key=f"xls_{bill_no}")
            with db:
                pdf = generate_bill_pdf(items_for_bill, user["shop_name"],
                                        user["owner_name"], bill_no)
                if pdf:
                    st.download_button("Download Bill (PDF)", data=pdf,
                                       file_name=f"{bill_no}.pdf",
                                       mime="application/pdf",
                                       use_container_width=True,
                                       key=f"pdf_{bill_no}")
