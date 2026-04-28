import streamlit as st
from schema import init_db
from auth import login_user, register_user
from utils.styles import GLOBAL_CSS

st.set_page_config(
    page_title="ShopKeeper Pro",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

init_db()

# ── Session defaults ──────────────────────────────────────────────────────────
_DEFAULTS = {
    "user":       None,
    "page":       "dashboard",
    "history":    [],          # navigation stack — list of page keys
    "cart":       [],
    "last_bill":  None,
    "edit_pid":   None,
    "edit_vid":   None,
}
for key, val in _DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val

# Human-readable page titles (also used by breadcrumb)
PAGE_TITLES = {
    "dashboard": "Dashboard",
    "inventory": "Inventory",
    "sales":     "Record Sale",
    "bills":     "Bills",
    "vendors":   "Vendors",
    "purchases": "Purchase Orders",
    "reports":   "Reports",
}


# ── NAVIGATION HELPERS ────────────────────────────────────────────────────────
def nav(page: str):
    """
    Navigate forward to a page.
    Pushes current page onto the history stack so back() can return to it.
    """
    current = st.session_state.page
    if current != page:                          # don't push duplicate entries
        history = st.session_state.history or []
        history.append(current)
        # Cap history at 20 entries so it never bloats
        st.session_state.history = history[-20:]
    st.session_state.page = page
    st.rerun()


def back():
    """
    Navigate to the previous page in the history stack.
    Falls back to dashboard if history is empty.
    """
    history = st.session_state.history or []
    if history:
        prev = history.pop()
        st.session_state.history = history
        st.session_state.page = prev
    else:
        st.session_state.page = "dashboard"
    st.rerun()


def can_go_back() -> bool:
    return bool(st.session_state.get("history"))


def prev_page_title() -> str:
    history = st.session_state.get("history", [])
    if history:
        return PAGE_TITLES.get(history[-1], "Back")
    return "Dashboard"


# ── LOGIN / SIGNUP ────────────────────────────────────────────────────────────
def show_auth():
    _, col, _ = st.columns([1, 1.1, 1])
    with col:
        st.markdown("""
        <div style="padding: 48px 0 32px; text-align: center;">
            <div style="
                width: 56px; height: 56px; background: #C9A84C;
                border-radius: 14px; margin: 0 auto 16px;
                display: flex; align-items: center; justify-content: center;
            ">
                <svg width="30" height="30" viewBox="0 0 30 30" fill="none">
                    <rect x="3" y="6" width="24" height="18" rx="2"
                          stroke="#0D0D0D" stroke-width="2.5"/>
                    <path d="M3 11h24" stroke="#0D0D0D" stroke-width="2.5"/>
                    <rect x="8" y="15" width="6" height="5" rx="1" fill="#0D0D0D"/>
                </svg>
            </div>
            <div style="font-size:26px; font-weight:800; color:#FFFFFF;
                        letter-spacing:-0.5px;">ShopKeeper Pro</div>
            <div style="font-size:13px; color:#444; margin-top:6px;">
                Inventory management for every local shop
            </div>
        </div>
        """, unsafe_allow_html=True)

        tab_in, tab_up = st.tabs(["Sign In", "Create Account"])

        with tab_in:
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password",
                                         placeholder="Enter your password")
                st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
                if st.form_submit_button("Sign In", use_container_width=True, type="primary"):
                    if not username or not password:
                        st.error("Please fill in both fields.")
                    else:
                        ok, user = login_user(username, password)
                        if ok:
                            st.session_state.user    = user
                            st.session_state.page    = "dashboard"
                            st.session_state.history = []
                            st.rerun()
                        else:
                            st.error("Incorrect username or password.")

        with tab_up:
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
            with st.form("signup_form"):
                shop_name  = st.text_input("Shop Name",   placeholder="e.g. Sharma General Store")
                owner_name = st.text_input("Owner Name",  placeholder="e.g. Rajesh Sharma")
                uname      = st.text_input("Username",    placeholder="e.g. rajesh123")
                c1, c2 = st.columns(2)
                with c1:
                    pw1 = st.text_input("Password",         type="password",
                                        placeholder="Min 6 chars")
                with c2:
                    pw2 = st.text_input("Confirm Password", type="password",
                                        placeholder="Repeat")
                st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
                if st.form_submit_button("Create Account", use_container_width=True,
                                         type="primary"):
                    if not all([shop_name, owner_name, uname, pw1, pw2]):
                        st.error("Please fill in all fields.")
                    elif pw1 != pw2:
                        st.error("Passwords do not match.")
                    elif len(pw1) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        ok, msg = register_user(shop_name, owner_name, uname, pw1)
                        if ok:
                            st.success("Account created. Please sign in.")
                        else:
                            st.error(msg)

        st.markdown("""
        <div style="text-align:center; margin-top:28px; padding-top:20px;
                    border-top:1px solid #1A1A1A; font-size:11px; color:#333;
                    letter-spacing:0.05em;">
            100% OFFLINE &nbsp;&nbsp;·&nbsp;&nbsp;
            NO INTERNET REQUIRED &nbsp;&nbsp;·&nbsp;&nbsp;
            DATA STAYS ON YOUR DEVICE
        </div>
        """, unsafe_allow_html=True)


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
def show_sidebar():
    user = st.session_state.user
    with st.sidebar:
        # Shop identity block
        st.markdown(f"""
        <div style="padding: 24px 20px 20px; border-bottom: 1px solid #1A1A1A;">
            <div style="font-size:15px; font-weight:700; color:#fff;
                        letter-spacing:-0.3px; margin-bottom:4px;">
                {user['shop_name']}
            </div>
            <div style="font-size:11px; color:#444; text-transform:uppercase;
                        letter-spacing:0.06em;">
                {user['owner_name']} &nbsp;·&nbsp; {user['role'].title()}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Back button (only shown when there's history) ─────────────────────
        if can_go_back():
            st.markdown("<div style='padding: 10px 12px 4px;'>", unsafe_allow_html=True)
            prev_title = prev_page_title()
            if st.button(
                f"← Back to {prev_title}",
                key="sidebar_back",
                use_container_width=True,
            ):
                back()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='padding: 8px 0;'>", unsafe_allow_html=True)

        nav_items = [
            ("dashboard", "Dashboard"),
            ("inventory", "Inventory"),
            ("sales",     "Record Sale"),
            ("bills",     "Bills"),
            ("vendors",   "Vendors"),
            ("purchases", "Purchase Orders"),
            ("reports",   "Reports"),
        ]

        for key, label in nav_items:
            active   = st.session_state.page == key
            btn_type = "primary" if active else "secondary"
            if st.button(label, key=f"nav_{key}",
                         use_container_width=True, type=btn_type):
                nav(key)

        st.markdown("</div>", unsafe_allow_html=True)

        # Sign out
        st.markdown(
            '<div style="border-top:1px solid #1A1A1A; padding: 12px 20px;">',
            unsafe_allow_html=True,
        )
        if st.button("Sign Out", key="signout", use_container_width=True):
            for k in ["user", "cart", "last_bill", "edit_pid", "edit_vid"]:
                st.session_state[k] = None if k != "cart" else []
            st.session_state.page    = "dashboard"
            st.session_state.history = []
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


# ── PAGE HEADER (title + breadcrumb + back button) ────────────────────────────
def page_header(title: str, subtitle: str = ""):
    """
    Renders the top banner.  Includes:
    - Breadcrumb trail showing history up to 3 levels deep
    - An inline Back button when there is history to go back to
    - The page title and optional subtitle
    """
    # Build breadcrumb HTML
    history  = st.session_state.get("history", [])
    crumb_parts = []
    for page_key in history[-3:]:          # show at most last 3 ancestors
        label = PAGE_TITLES.get(page_key, page_key.title())
        crumb_parts.append(
            f"<span style='color:#444;cursor:pointer'>{label}</span>"
            "<span style='color:#2A2A2A;margin:0 6px'>/</span>"
        )
    crumb_parts.append(f"<span style='color:#C9A84C;font-weight:600'>{title}</span>")
    breadcrumb_html = "".join(crumb_parts)

    st.markdown(f"""
    <div class="page-header">
        <div style="font-size:11px; color:#444; margin-bottom:8px;
                    letter-spacing:0.03em; line-height:1;">
            {breadcrumb_html}
        </div>
        <h1>{title}</h1>
        {f'<p>{subtitle}</p>' if subtitle else ''}
    </div>
    """, unsafe_allow_html=True)

    # Inline back button rendered as a Streamlit widget (below the banner)
    if can_go_back():
        prev_title = prev_page_title()
        col_back, col_rest = st.columns([1.4, 6])
        with col_back:
            if st.button(f"← Back to {prev_title}", key=f"back__{title}"):
                back()
        # col_rest intentionally left empty — acts as a spacer


# ── ROUTER ────────────────────────────────────────────────────────────────────
def show_app():
    show_sidebar()
    p = st.session_state.page

    if p == "dashboard":
        from pages.dashboard import show;  show(page_header, nav)
    elif p == "inventory":
        from pages.inventory import show;  show(page_header, nav)
    elif p == "sales":
        from pages.sales     import show;  show(page_header, nav)
    elif p == "bills":
        from pages.bills     import show;  show(page_header, nav)
    elif p == "vendors":
        from pages.vendors   import show;  show(page_header, nav)
    elif p == "purchases":
        from pages.purchases import show;  show(page_header, nav)
    elif p == "reports":
        from pages.reports   import show;  show(page_header, nav)


# ── ENTRY POINT ───────────────────────────────────────────────────────────────
if st.session_state.user is None:
    show_auth()
else:
    show_app()
