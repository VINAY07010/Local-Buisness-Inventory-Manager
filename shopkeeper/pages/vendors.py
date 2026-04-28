import streamlit as st
from db_utils import get_all_vendors, add_vendor, update_vendor, delete_vendor, get_all_products

def show(page_header, nav):
    page_header("Vendors", "Manage your suppliers and their contact details")

    tab_list, tab_add = st.tabs(["All Vendors", "Add Vendor"])

    with tab_list:
        vendors  = get_all_vendors()
        products = get_all_products()

        if not vendors:
            st.markdown('<div class="info-box">No vendors added yet. Add your first vendor.</div>', unsafe_allow_html=True)
        else:
            for v in vendors:
                linked = [p for p in products if p.get("vendor_id") == v["id"]]
                with st.expander(f'{v["name"]}  —  {v["category"] or "General"}  —  {len(linked)} products linked'):
                    left, right = st.columns([1.6, 1])
                    with left:
                        st.markdown(f"""
                        <div class="vendor-card">
                            <div class="vendor-card-name">{v['name']}</div>
                            <div class="vendor-card-cat">{v['category'] or 'General'}</div>
                            <div class="vendor-row"><span class="vendor-row-label">Phone</span><span class="vendor-row-value">{v['phone'] or '—'}</span></div>
                            <div class="vendor-row"><span class="vendor-row-label">Email</span><span class="vendor-row-value">{v['email'] or '—'}</span></div>
                            <div class="vendor-row"><span class="vendor-row-label">Products</span><span class="vendor-row-value">{len(linked)} linked</span></div>
                            <div class="vendor-row"><span class="vendor-row-label">Notes</span><span class="vendor-row-value" style="font-size:11px">{v['notes'] or '—'}</span></div>
                        </div>
                        """, unsafe_allow_html=True)
                        if linked:
                            st.markdown("<span style='font-size:11px;color:#555'>Linked products:</span>", unsafe_allow_html=True)
                            for p in linked[:5]:
                                st.caption(f"  {p['name']}  —  Stock: {p['quantity']:.0f} {p['unit']}")
                            if len(linked) > 5:
                                st.caption(f"  ...and {len(linked)-5} more")

                    with right:
                        if st.session_state.user.get("role") == "admin":
                            if st.button("Edit",   key=f"ve_{v['id']}"):
                                st.session_state.edit_vid = v["id"]
                                st.rerun()
                            if st.button("Delete", key=f"vd_{v['id']}"):
                                delete_vendor(v["id"])
                                st.success("Vendor deleted.")
                                st.rerun()

            if st.session_state.get("edit_vid"):
                vid = st.session_state.edit_vid
                v   = next((x for x in vendors if x["id"] == vid), None)
                if v:
                    st.divider()
                    st.markdown(f'<p class="section-header">Edit Vendor — {v["name"]}</p>', unsafe_allow_html=True)
                    _vendor_form(v)

    with tab_add:
        st.markdown('<p class="section-header">Add New Vendor</p>', unsafe_allow_html=True)
        _vendor_form(None)


def _vendor_form(existing=None):
    is_edit = existing is not None
    vid = existing["id"] if is_edit else None
    with st.form(key=f"vf_{vid or 'new'}"):
        c1, c2 = st.columns(2)
        with c1:
            name     = st.text_input("Vendor Name *",    value=existing["name"]     if is_edit else "")
            phone    = st.text_input("Phone Number",      value=existing["phone"] or "" if is_edit else "")
            email    = st.text_input("Email",             value=existing["email"] or "" if is_edit else "")
        with c2:
            category = st.text_input("Product Category", value=existing["category"] or "" if is_edit else "",
                                     placeholder="e.g. FMCG, Medicines, Electronics")
            notes    = st.text_area("Notes",              value=existing["notes"] or "" if is_edit else "",
                                    placeholder="Delivery schedule, minimum order, payment terms...",
                                    height=100)
        submitted = st.form_submit_button("Update Vendor" if is_edit else "Add Vendor",
                                          type="primary", use_container_width=True)
        if submitted:
            if not name:
                st.error("Vendor name is required.")
            else:
                if is_edit:
                    update_vendor(vid, name, phone, email, category, notes)
                    st.success("Vendor updated.")
                    st.session_state.edit_vid = None
                else:
                    ok, msg = add_vendor(name, phone, email, category, notes)
                    if ok: st.success(msg)
                    else:  st.error(msg)
                st.rerun()
