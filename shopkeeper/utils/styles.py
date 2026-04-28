GLOBAL_CSS = """
<style>
/* ── Reset & Base ─────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 1200px;
}

/* ── Typography ───────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    letter-spacing: 0.01em;
}

/* ── Page Header Banner ───────────────────────────────────── */
.page-header {
    background: linear-gradient(135deg, #161616 0%, #1C1C1C 100%);
    border-bottom: 1px solid #2A2A2A;
    padding: 24px 32px 20px;
    margin: -1rem -1rem 2rem -1rem;
}
.page-header h1 {
    font-size: 22px;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0 0 4px 0;
    letter-spacing: -0.3px;
}
.page-header p {
    font-size: 13px;
    color: #666;
    margin: 0;
}

/* ── Sidebar ──────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: #0A0A0A !important;
    border-right: 1px solid #1E1E1E !important;
    width: 240px !important;
}
section[data-testid="stSidebar"] > div {
    padding: 0 !important;
}

/* Sidebar nav buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    color: #666 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 12px 20px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    width: 100% !important;
    letter-spacing: 0.02em !important;
    border-left: 3px solid transparent !important;
    transition: all 0.15s ease !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #161616 !important;
    color: #E8E8E8 !important;
    border-left-color: #444 !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #161616 !important;
    color: #C9A84C !important;
    border-left: 3px solid #C9A84C !important;
    font-weight: 600 !important;
}

/* ── Inputs ───────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: #1A1A1A !important;
    border: 1px solid #2A2A2A !important;
    border-radius: 8px !important;
    color: #E8E8E8 !important;
    font-size: 13px !important;
    padding: 10px 14px !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: #C9A84C !important;
    box-shadow: 0 0 0 1px #C9A84C22 !important;
}
.stTextInput label, .stTextArea label, .stNumberInput label,
.stSelectbox label, .stDateInput label {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #888 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.07em !important;
    margin-bottom: 4px !important;
}

/* ── Selectbox ────────────────────────────────────────────── */
.stSelectbox > div > div {
    background: #1A1A1A !important;
    border: 1px solid #2A2A2A !important;
    border-radius: 8px !important;
    color: #E8E8E8 !important;
}

/* ── Buttons ──────────────────────────────────────────────── */
.stButton > button {
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    padding: 10px 20px !important;
    transition: all 0.15s ease !important;
    letter-spacing: 0.03em !important;
    border: 1px solid #2A2A2A !important;
    background: #1A1A1A !important;
    color: #E8E8E8 !important;
}
.stButton > button:hover {
    background: #242424 !important;
    border-color: #444 !important;
}
.stButton > button[kind="primary"] {
    background: #C9A84C !important;
    color: #000000 !important;
    border-color: #C9A84C !important;
    font-weight: 700 !important;
}
.stButton > button[kind="primary"]:hover {
    background: #D4B86A !important;
    border-color: #D4B86A !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px #C9A84C33 !important;
}

/* ── Metric Cards ─────────────────────────────────────────── */
div[data-testid="metric-container"] {
    background: #161616 !important;
    border: 1px solid #222 !important;
    border-radius: 12px !important;
    padding: 20px !important;
    position: relative;
    overflow: hidden;
}
div[data-testid="metric-container"]::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #C9A84C, transparent);
}
div[data-testid="metric-container"] label {
    font-size: 11px !important;
    color: #555 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    font-weight: 600 !important;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    font-size: 28px !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    letter-spacing: -0.5px !important;
}
div[data-testid="stMetricDelta"] svg { display: none; }
div[data-testid="stMetricDelta"] { font-size: 12px !important; color: #555 !important; }

/* ── Tabs ─────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #222 !important;
    gap: 0 !important;
    padding: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #555 !important;
    border-bottom: 2px solid transparent !important;
    padding: 12px 24px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    margin-bottom: -1px !important;
}
.stTabs [aria-selected="true"] {
    color: #C9A84C !important;
    border-bottom-color: #C9A84C !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #E8E8E8 !important;
    background: transparent !important;
}

/* ── Expander ─────────────────────────────────────────────── */
details {
    background: #161616 !important;
    border: 1px solid #222 !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
    overflow: hidden !important;
}
details summary {
    padding: 14px 18px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #E8E8E8 !important;
    cursor: pointer !important;
}
details[open] summary {
    border-bottom: 1px solid #222 !important;
    color: #C9A84C !important;
}

/* ── Data Table ───────────────────────────────────────────── */
.stDataFrame {
    border: 1px solid #222 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}
.stDataFrame [data-testid="stDataFrameResizable"] {
    background: #161616 !important;
}

/* ── Divider ──────────────────────────────────────────────── */
hr { border: none !important; border-top: 1px solid #1E1E1E !important; margin: 24px 0 !important; }

/* ── Alerts ───────────────────────────────────────────────── */
.stAlert {
    border-radius: 10px !important;
    border: none !important;
    font-size: 13px !important;
}

/* ── File Uploader ────────────────────────────────────────── */
.stFileUploader > div {
    background: #161616 !important;
    border: 1px dashed #2A2A2A !important;
    border-radius: 10px !important;
}

/* ── Progress bar ─────────────────────────────────────────── */
.stProgress > div > div > div {
    background: #C9A84C !important;
}

/* ── Scrollbar ────────────────────────────────────────────── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #2A2A2A; border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: #3A3A3A; }

/* ── Custom Components ────────────────────────────────────── */
.stat-card {
    background: #161616;
    border: 1px solid #222;
    border-radius: 12px;
    padding: 20px;
    position: relative;
    overflow: hidden;
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #C9A84C, transparent);
}
.stat-card-label {
    font-size: 11px;
    color: #555;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 600;
    margin-bottom: 8px;
}
.stat-card-value {
    font-size: 28px;
    font-weight: 800;
    color: #fff;
    letter-spacing: -0.5px;
}
.stat-card-sub {
    font-size: 12px;
    color: #444;
    margin-top: 4px;
}

.section-header {
    font-size: 16px;
    font-weight: 700;
    color: #E8E8E8;
    letter-spacing: -0.2px;
    margin: 0 0 16px 0;
    padding-bottom: 12px;
    border-bottom: 1px solid #1E1E1E;
}

.badge-red    { background:#2A0A0A; color:#F87171; border:1px solid #4A1A1A; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
.badge-green  { background:#0A2A0A; color:#4ADE80; border:1px solid #1A4A1A; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
.badge-gold   { background:#2A1E00; color:#C9A84C; border:1px solid #4A3800; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
.badge-gray   { background:#1A1A1A; color:#888;    border:1px solid #2A2A2A; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }

.alert-low {
    background: #1C1400;
    border: 1px solid #3A2C00;
    border-left: 3px solid #C9A84C;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    font-size: 13px;
    color: #E8E8E8;
}
.info-box {
    background: #0D1A2A;
    border: 1px solid #1A2E44;
    border-left: 3px solid #3B82F6;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 8px 0;
    font-size: 13px;
    color: #93C5FD;
}
.success-box {
    background: #0A1A0A;
    border: 1px solid #1A3A1A;
    border-left: 3px solid #22C55E;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 6px 0;
    font-size: 13px;
    color: #E8E8E8;
}

.vendor-card {
    background: #161616;
    border: 1px solid #222;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 12px;
    transition: border-color 0.2s;
}
.vendor-card:hover { border-color: #333; }
.vendor-card-name { font-size: 15px; font-weight: 700; color: #E8E8E8; margin-bottom: 4px; }
.vendor-card-cat  { font-size: 12px; color: #555; margin-bottom: 12px; }
.vendor-row { display:flex; justify-content:space-between; padding:5px 0; border-bottom:1px solid #1A1A1A; font-size:12px; }
.vendor-row:last-child { border-bottom:none; }
.vendor-row-label { color:#555; }
.vendor-row-value { color:#E8E8E8; font-weight:500; }

/* ── Login Page ───────────────────────────────────────────── */
.login-container {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
}
.login-card {
    background: #161616;
    border: 1px solid #222;
    border-radius: 16px;
    padding: 40px;
    width: 100%;
}
.login-brand {
    text-align: center;
    margin-bottom: 32px;
}
.login-brand-name {
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.5px;
}
.login-brand-sub {
    font-size: 13px;
    color: #444;
    margin-top: 4px;
}
.login-divider {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 20px 0;
    font-size: 11px;
    color: #333;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}
.login-divider::before, .login-divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #222;
}

/* ── Mobile ───────────────────────────────────────────────── */
@media (max-width: 768px) {
    .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; }
    .page-header { padding: 16px; margin: -0.75rem -0.75rem 1.5rem -0.75rem; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { font-size: 22px !important; }
}

/* ── Back Button ──────────────────────────────────────────── */
/* Targets buttons whose label starts with the left arrow */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:has-text("← Back"),
.stButton > button[kind="secondary"]:has-text("← Back") {
    color: #C9A84C !important;
    border-color: #3A2C00 !important;
    background: #1C1400 !important;
    font-size: 12px !important;
    font-weight: 500 !important;
}
.stButton > button[kind="secondary"]:has-text("← Back"):hover {
    background: #2A2000 !important;
    border-color: #C9A84C !important;
}

/* Breadcrumb row sits inside page-header, no extra spacing needed */
.page-header .breadcrumb {
    font-size: 11px;
    color: #444;
    margin-bottom: 8px;
    letter-spacing: 0.03em;
}

</style>
"""
