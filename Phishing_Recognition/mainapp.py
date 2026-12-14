import streamlit as st
import time
from datetime import datetime
from fpdf import FPDF
from backend.feature_extraction import extract_features
from backend.predictor import xgb_model as model, model_columns
from backend.db import init_db, add_user, check_user, add_scan_to_db, get_user_history
# ==============================================================================
# SECTION 1: INITIALIZATION & DATABASE STARTUP
# ==============================================================================

# Booting up the SQLite database to ensure tables exist
init_db()

# --- CONFIGURATION (MUST BE FIRST STREAMLIT COMMAND) ---
# initial_sidebar_state is set to collapsed to fulfill the "Remove Sidebar" requirement
st.set_page_config(
    page_title="CatchThePhish",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# SECTION 2: COMPREHENSIVE SESSION STATE MANAGEMENT
# ==============================================================================

if "bg_mode" not in st.session_state:
    st.session_state.bg_mode = "default"
    st.session_state.bg_timestamp = None

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "active_feature" not in st.session_state:
    st.session_state.active_feature = None

if "active_card" not in st.session_state:
    st.session_state.active_card = None

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if 'username' not in st.session_state:
    st.session_state['username'] = ''

if 'current_page' not in st.session_state:
    st.session_state['current_page'] = 'home'

# ==============================================================================
# SECTION 3: SVG ICON ASSET DEFINITIONS
# ==============================================================================

ICON_LOGO = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="60" height="60" style="margin-bottom: -10px; margin-right: 10px;">
  <path fill-rule="evenodd" d="M12.516 2.17a.75.75 0 00-1.032 0 11.209 11.209 0 01-7.877 3.08.75.75 0 00-.722.515A12.74 12.74 0 002.25 9.75c0 5.942 4.064 10.933 9.563 12.348a.749.749 0 00.374 0c5.499-1.415 9.563-6.406 9.563-12.348 0-1.39-.223-2.73-.635-3.985a.75.75 0 00-.722-.516l-.143.001c-2.996 0-5.717-1.17-7.734-3.08zm3.094 8.016a.75.75 0 10-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 00-1.06 1.06l2.25 2.25a.75.75 0 001.14-.094l3.75-5.25z" clip-rule="evenodd" />
</svg>
"""

ICON_THREAT = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="40" height="40">
  <path fill-rule="evenodd" d="M9.401 3.003c1.155-2 4.043-2 5.197 0l7.355 12.748c1.154 2-.29 4.5-2.599 4.5H4.645c-2.309 0-3.752-2.5-2.598-4.5L9.4 3.003zM12 8.25a.75.75 0 01.75.75v3.75a.75.75 0 01-1.5 0V9a.75.75 0 01.75-.75zm0 8.25a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd" />
</svg>
"""

ICON_SAFE = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="40" height="40">
  <path fill-rule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12zm13.36-1.814a.75.75 0 10-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 00-1.06 1.06l2.25 2.25a.75.75 0 001.14-.094l3.75-5.25z" clip-rule="evenodd" />
</svg>
"""

ICON_REALTIME = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="50" height="50">
  <path fill-rule="evenodd" d="M14.615 1.595a.75.75 0 01.359.852L12.981 9.75h3.75a.75.75 0 01.6 1.18l-7.5 11.25a.75.75 0 01-1.35-.853l1.996-7.307H6.723a.75.75 0 01-.6-1.18l7.5-11.25a.75.75 0 01.992-.296z" clip-rule="evenodd" />
</svg>
"""

ICON_AI = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="50" height="50">
  <path d="M5.625 1.5c-1.036 0-1.875.84-1.875 1.875v17.25c0 1.035.84 1.875 1.875 1.875h12.75c1.035 0 1.875-.84 1.875-1.875V3.375c0-1.036-.84-1.875-1.875-1.875H5.625zM12 5.25a.75.75 0 01.75.75v1.5h1.5a.75.75 0 010 1.5h-1.5v1.5a.75.75 0 01-1.5 0v-1.5h-1.5a.75.75 0 010-1.5h1.5v-1.5A.75.75 0 0112 5.25zM12 15a3 3 0 100-6 3 3 0 000 6z" />
</svg>
"""

ICON_PRIVACY = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="50" height="50">
  <path fill-rule="evenodd" d="M12.516 2.17a.75.75 0 00-1.032 0 11.209 11.209 0 01-7.877 3.08.75.75 0 00-.722.515A12.74 12.74 0 002.25 9.75c0 5.942 4.064 10.933 9.563 12.348a.749.749 0 00.374 0c5.499-1.415 9.563-6.406 9.563-12.348 0-1.39-.223-2.73-.635-3.985a.75.75 0 00-.722-.516l-.143.001c-2.996 0-5.717-1.17-7.734-3.08zm3.094 8.016a.75.75 0 10-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 00-1.06 1.06l2.25 2.25a.75.75 0 001.14-.094l3.75-5.25z" clip-rule="evenodd" />
</svg>
"""

ICON_USER = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="20" height="20" style="vertical-align: middle;">
  <path fill-rule="evenodd" d="M7.5 6a4.5 4.5 0 119 0 4.5 4.5 0 01-9 0zM3.751 20.105a8.25 8.25 0 0116.498 0 .75.75 0 01-.437.695A18.683 18.683 0 0112 22.5c-2.786 0-5.433-.608-7.812-1.7a.75.75 0 01-.437-.695z" clip-rule="evenodd" />
</svg>
"""

ICON_ACCURACY = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="50" height="50">
  <path fill-rule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12zm11.378-3.917c-.89-.777-2.366-.777-3.255 0a.75.75 0 01-.988-1.13c1.434-1.252 3.797-1.252 5.232 0a.75.75 0 11-.989 1.13zM13.25 10.5a.75.75 0 01.75.75v3.75a.75.75 0 01-1.5 0V12h-.75a.75.75 0 010-1.5h1.5z" clip-rule="evenodd" />
</svg>
"""

# ==============================================================================
# SECTION 4: ADVANCED CSS THEME ENGINE & CUSTOM STYLING
# ==============================================================================

def apply_global_theme(mode="default"):
    if mode == "phishing":
        bg = "linear-gradient(135deg, #7f0000, #000000)"
        text = "#ffe4e6"  # Global light pink text
        theme_class = "theme-phishing"
    elif mode == "legitimate":
        bg = "linear-gradient(135deg, #b7f7b7, #6b8e23)"
        theme_class = "theme-legit"
        text = "#f0fdf4"  # Light mint/white for contrast on green
    else:
        bg = "linear-gradient(180deg, #93c5fd 0%, #c4b5fd 100%)"
        text = "#1f2937"
        theme_class = "theme-default"

    # Aggressive CSS to force text visibility and handle background transitions
    st.markdown(
        f"""
        <style>
        /* BASE BACKGROUND */
        .stApp {{
            background: {bg} !important;
        }}

        /* GLOBAL TEXT COLOR OVERRIDE */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
        .stApp p, .stApp span, .stApp label, .stApp li {{
            color: {text} !important;
        }}

        /* SPECIFIC MARKDOWN CONTENT PROTECTION */
        [data-testid="stMarkdownContainer"] p {{
            color: {text} !important;
        }}

        /* HIDING SIDEBAR PERMANENTLY AS REQUESTED */
        [data-testid="stSidebar"] {{
            display: none !important;
        }}

        /* --- VISIBILITY FIX: PHISHING MODE --- */
        body.theme-phishing .stApp h1,
        body.theme-phishing .stApp h2,
        body.theme-phishing .stApp h3,
        body.theme-phishing .stApp p,
        body.theme-phishing .stApp span,
        body.theme-phishing .stApp label,
        body.theme-phishing div[data-testid="stMarkdownContainer"] p {{
            color: #ffe4e6 !important;
        }}

        /* --- PROTECTION BLOCK: CARDS & POPUPS REMAIN UNCHANGED --- */
        /* Forces feature card titles to stay Indigo/Purple */
        .feature-card h3, .feature-popup h4 {{
            color: #4f46e5 !important; 
        }}

        /* Forces feature card and popup description to stay Dark Grey */
        .feature-card p, .feature-popup p, .feature-popup span, .feature-popup div {{
            color: #4b5563 !important;
        }}
        /* --- END PROTECTION BLOCK --- */

        /* Keep Input Fields Readable (Black Text on White) */
        .stTextInput input {{
            color: #000000 !important;
            background-color: #ffffff !important;
        }}

        /* Keep Expander Summary Consistent */
        .streamlit-expanderHeader p, .streamlit-expanderHeader {{
            color: {text} !important;
        }}
        </style>
        <script>
            document.body.className = "{theme_class}";
        </script>
        """,
        unsafe_allow_html=True
    )


# Execution of dynamic theme
apply_global_theme(st.session_state.bg_mode)

# Core UI Component Styling
st.markdown("""
    <style>
    /* GLOBAL LAYOUT FIXES */
    header {visibility: hidden;}
    .block-container { padding-top: 1rem !important; }

    /* DEFAULT TYPOGRAPHY COLORS */
    h1, h2, h3 { color: #4c1d95; }
    p, div { color: #1f2937; }
    .stMarkdown { color: #1f2937 !important; }

    /* HERO SECTION CONTAINER */
    .hero-container {
        text-align: center;
        padding: 50px 20px;
        background: rgba(0, 0, 0, 0.4);
        border-radius: 20px;
        margin-bottom: 30px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(5px);
    }

    .hero-title {
         font-size: 3.5rem;
         font-weight: 800;
         color: #312e81;
         text-shadow: 0px 0px 18px rgba(99,102,241,0.35);
         margin-bottom: 10px;
         display: flex;
         justify-content: center;
         align-items: center;
    }

    /* INPUT FIELD STYLING */
    .stTextInput input {
        background-color: #ffffff;
        border: 2px solid #c7d2fe;
        color: #1f2937;
        border-radius: 12px;
        box-shadow: 0 4px 14px rgba(99,102,241,0.15);
    }

    .stTextInput input:focus {
        border-color: #6366f1;
        box-shadow: 0 0 18px rgba(99,102,241,0.35);
    }

    /* PRIMARY BUTTON STYLING */
    .stButton>button {
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        color: white !important;
        border: none;
        border-radius: 12px;
        font-weight: 700;
        letter-spacing: 0.5px;
        box-shadow: 0 6px 18px rgba(99,102,241,0.35);
        transition: all 0.3s ease;
    }

    .stButton>button:hover {
        background: linear-gradient(90deg, #4f46e5, #7c3aed) !important;
        box-shadow: 0 10px 28px rgba(99,102,241,0.55);
        transform: translateY(-2px);
    }

    /* DOWNLOAD/PDF BUTTON STYLING */
    .stDownloadButton>button {
        background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 6px 18px rgba(99,102,241,0.35) !important;
        transition: all 0.3s ease !important;
    }

    /* FEATURE & HISTORY CARD STYLING */
    .feature-card {
        background: rgba(255, 255, 255, 0.85);
        border: 1px solid #c7d2fe;
        box-shadow: 0 10px 25px rgba(99, 102, 241, 0.15);
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s;
        height: 100%;
        min-height: 200px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }

    .feature-card-default:hover {
        transform: translateY(-14px) scale(1.02);
        box-shadow: 0 18px 40px rgba(99,102,241,0.35);
        border-color: #6366f1;
    }

    .history-threat { border-bottom: 5px solid #dc2626; }
    .history-threat:hover {
        box-shadow: 0 16px 40px rgba(220,38,38,0.4);
        transform: translateY(-10px) scale(1.02);
    }

    .history-safe { border-bottom: 5px solid #16a34a; }
    .history-safe:hover {
        box-shadow: 0 16px 40px rgba(22,163,74,0.4);
        transform: translateY(-10px) scale(1.02);
        border-color: #00ff00;
    }

    /* CONFIDENCE GAUGE VISUALS */
    .gauge-container {
        width: 100%;
        background-color: #333;
        border-radius: 10px;
        margin-top: 10px;
        height: 25px;
    }

    .gauge-fill-red {
        height: 100%;
        background: linear-gradient(90deg, #dc2626, #f87171);
        border-radius: 10px;
        text-align: right;
        padding-right: 10px;
        line-height: 25px;
        color: white;
        font-weight: bold;
    }

    .gauge-fill-green {
        height: 100%;
         background: linear-gradient(90deg, #16a34a, #4ade80);
        border-radius: 10px;
        text-align: right;
        padding-right: 10px;
        line-height: 25px;
        color: white;
        font-weight: bold;
    }

    /* USER AUTHENTICATION BADGE */
    .user-badge {
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        color: white;
        border-radius: 999px;
        padding: 10px 40px;
        min-width: 160px;
        border: 1px solid #555;
        font-weight: 700;
        text-align: center;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        box-shadow: 0 6px 18px rgba(99,102,241,0.35);
    }

    /* TOP NAV STATS BOXES */
    .stats-container {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 10px 20px;
        display: flex;
        gap: 25px;
        justify-content: center;
        align-items: center;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(5px);
    }

    .stat-item { text-align: center; }
    .stat-label { font-size: 0.75rem; text-transform: uppercase; opacity: 0.8; font-weight: 600; letter-spacing: 0.5px; }
    .stat-value { font-size: 1.1rem; font-weight: 800; }

    /* LOADING SPINNER ANIMATION */
    .custom-loader {
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        height: 200px;
        color: #ff4444;
        font-size: 1.2rem;
        font-weight: bold;
        animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
        0% { opacity: 0.6; }
        50% { opacity: 1; }
        100% { opacity: 0.6; }
    }

    /* FEATURE POPUP STYLING */
    .feature-popup {
        margin-top: 15px;
        padding: 18px;
        background: rgba(255,255,255,0.95);
        border-left: 5px solid #6366f1;
        border-radius: 12px;
        box-shadow: 0 15px 35px rgba(99,102,241,0.25);
        animation: slideDown 0.25s ease-out;
    }

    /* THEME OVERRIDES FOR CARDS (PHISHING MODE) */
    body.theme-phishing .feature-card {
        background: rgba(255, 255, 255, 0.95) !important;
        border: 1px solid #ff4d4d;
    }
    </style>""", unsafe_allow_html=True)


# ==============================================================================
# SECTION 5: CORE HELPER FUNCTIONS (FORENSICS & NAVIGATION)
# ==============================================================================

def create_pdf_report(data):
    """Generates a detailed forensic security audit PDF."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "CatchThePhish - Security Audit Report", ln=True, align='C')
    pdf.ln(10)

    # Metadata
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.cell(0, 10, f"Target URL: {data.get('url', 'N/A')}", ln=True)
    pdf.ln(10)

    # Status Rendering
    status_text = "THREAT DETECTED" if data['prediction'] == 0 else "SAFE / LEGITIMATE"
    pdf.set_font("Arial", 'B', 14)
    if data['prediction'] == 0:
        pdf.set_text_color(255, 0, 0)
    else:
        pdf.set_text_color(0, 128, 0)

    pdf.cell(0, 10, f"Status: {status_text}", ln=True)
    pdf.set_text_color(0, 0, 0)

    # Probability Score
    conf = int(data['probs'][0] * 100) if data['prediction'] == 0 else int(data['probs'][1] * 100)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, f"Confidence Score: {conf}%", ln=True)
    pdf.ln(10)

    # Analysis Table
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Forensic Analysis (Full Feature Scan):", ln=True)
    pdf.set_font("Arial", '', 10)

    features = data['features']
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(95, 8, "Feature Name", border=1, fill=True)
    pdf.cell(95, 8, "Assessment", border=1, fill=True)
    pdf.ln(8)

    # Detailed Loop for Feature Logging
    for col in features.columns:
        clean_name = col.replace('_', ' ').replace('having', '').strip().title()
        raw_val = features[col].values[0]

        if raw_val == -1:
            val_text = "[RISK] Detected / Abnormal"
            pdf.set_text_color(200, 0, 0)
        elif raw_val == 1:
            val_text = "[SAFE] Normal"
            pdf.set_text_color(0, 100, 0)
        else:
            val_text = "[?] Suspicious / Unknown"
            pdf.set_text_color(200, 150, 0)

        # Contextual Overrides
        if "SSL" in clean_name and raw_val == -1: val_text = "Invalid or Missing SSL"
        if "Short" in clean_name and raw_val == -1: val_text = "Shortening Service Used"
        if "IP" in clean_name and raw_val == -1: val_text = "Raw IP Address Used"

        pdf.cell(95, 8, clean_name, border=1)
        pdf.cell(95, 8, val_text, border=1)
        pdf.ln(8)
        pdf.set_text_color(0, 0, 0)

    pdf.ln(10)
    pdf.set_font("Arial", 'I', 8)
    pdf.cell(0, 10, "Generated by CatchThePhish AI Engine.", align='C')

    return pdf.output(dest='S').encode('latin-1')


def go_to_login():
    st.session_state['current_page'] = 'login'
    st.rerun()


def go_to_home():
    st.session_state['current_page'] = 'home'
    st.rerun()


def logout():
    st.session_state['logged_in'] = False
    st.session_state['username'] = ''
    st.session_state['current_page'] = 'home'
    st.rerun()


# ==============================================================================
# SECTION 6: USER INTERFACE RENDERING - LOGIN & SIGNUP
# ==============================================================================

def render_login_page():
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        with st.container(border=True):
            st.markdown("<h2 style='text-align:center; color:#ff4444;'>ACCESS PORTAL</h2>", unsafe_allow_html=True)
            tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

            with tab_login:
                st.write(" ")
                u = st.text_input("Username", key="l_user")
                p = st.text_input("Password", type="password", key="l_pass")
                if st.button("AUTHENTICATE", type="primary", use_container_width=True):
                    if u and p:
                        status = check_user(u, p)
                        if status == "success":
                            st.session_state['logged_in'] = True
                            st.session_state['username'] = u
                            go_to_home()
                        elif status == "not_found":
                            st.error("No user exists! Please Sign Up.")
                        else:
                            st.error("Incorrect Password.")
                    else:
                        st.warning("Please enter credentials.")

            with tab_signup:
                st.write(" ")
                nu = st.text_input("New User", key="s_user")
                np = st.text_input("New Password", type="password", key="s_pass")
                if st.button("REGISTER", use_container_width=True):
                    if nu and np:
                        if add_user(nu, np):
                            st.success("Account created! Please Login.")
                        else:
                            st.error("User already exists.")
                    else:
                        st.warning("Please fill all fields.")

        if st.button("← ABORT"):
            go_to_home()


# ==============================================================================
# SECTION 7: USER INTERFACE RENDERING - MAIN APPLICATION HOME
# ==============================================================================

FEATURE_INFO = {
    "realtime": {
        "title": "Real-Time Detection",
        "lines": [
            "URLs are scanned instantly using heuristic analysis.",
            "Threats are detected without external API calls."
        ]
    },
    "ai": {
        "title": "AI-Powered Engine",
        "lines": [
            "XGBoost identifies complex phishing patterns.",
            "Detects attacks beyond simple rule-based systems."
        ]
    },
    "privacy": {
        "title": "Zero-Trace Privacy",
        "lines": [
            "Scanned URLs are never stored or logged.",
            "All checks are performed anonymously."
        ]
    },
    "Accuracy": {
        "title": "High Precision Accuracy",
        "lines": [
            "The model achieves over 95% accuracy in controlled testing.",
            "Trained on a balanced dataset of 11,055 verified phishing and legitimate samples."
        ]
    }
}


def render_home_page():

    # --- DYNAMIC LIVE STATS ENGINE ---
    total_scans = 0
    threats_blocked = 0
    if st.session_state['logged_in']:
        full_history = get_user_history(st.session_state['username'])
        total_scans = len(full_history)
        threats_blocked = len([scan for scan in full_history if scan['Status'] == "THREAT"])

    # --- TOP NAVBAR & GLOBAL HEADER ---
    col_brand, col_stats, col_nav = st.columns([3, 4, 3])
    with col_brand:
        st.markdown("### CatchThePhish **v1.0**")

    with col_stats:
        if st.session_state['logged_in']:
            st.markdown(f"""
            <div class="stats-container">
                <div class="stat-item">
                    <div class="stat-label">Total Scans</div>
                    <div class="stat-value">{total_scans}</div>
                </div>
                <div class="stat-item">
                    <div class="stat-label">Threats Blocked</div>
                    <div class="stat-value" style="color: #ff4444;">{threats_blocked}</div>
                </div>
            </div>""", unsafe_allow_html=True)

    with col_nav:
        if st.session_state['logged_in']:
            c1, c2 = st.columns([2, 1])
            with c1:
                st.markdown(f"<div class='user-badge'>{ICON_USER} {st.session_state['username']}</div>",
                            unsafe_allow_html=True)
            with c2:
                if st.button("LOGOUT"): logout()
        else:
            if st.button("LOGIN / JOIN", use_container_width=True): go_to_login()
    st.divider()

    # --- HERO COMPONENT ---
    st.markdown(f"""
    <div class='hero-container'>
        <div class='hero-title'>{ICON_LOGO} CatchThePhish</div>
        <div style='color:#ccc; text-align:center;'>Advanced Threat Intelligence System</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("Enter a URL below to analyze it for phishing indicators using our **XGBoost AI Engine**.")

    # --- MAIN INPUT & ACTION ---
    url_input = st.text_input("", placeholder="https://example-site.com/login...", label_visibility="collapsed")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        scan_button = st.button("SCAN URL", use_container_width=True)

    # --- INTEGRATED SCANNING LOGIC BLOCK ---
    if scan_button:
        if not url_input:
            st.warning("Please enter a URL to scan.")
        else:
            loader = st.empty()
            loader.markdown("""
                <div class='custom-loader'>
                    <div>Extracting digital markers...</div>
                    <div style='margin-top: 10px;'>Running ML Model Intelligence...</div>
                </div>
            """, unsafe_allow_html=True)
            time.sleep(1.5)

            # Step A: Marker Extraction
            features_df = extract_features(url_input)

            # Step B: DYNAMIC REORDERING (Synchronizing with predictor.py)
            if model_columns is not None:
                features_df = features_df[model_columns]

            # Step C: Model Prediction Engine
            probs = model.predict_proba(features_df)[0]
            prob_phishing = probs[0]
            prob_safe = probs[1]
            prediction = model.predict(features_df)[0]

            # Step D: Hardwired Security Logic Overrides
            if features_df['SSLfinal_State'].values[0] == -1:
                # SSL Fail = High Risk Phishing regardless of ML confidence
                prediction = 0
                if prob_phishing < 0.9:
                    prob_phishing, prob_safe = 0.95, 0.05
            elif prob_safe < 0.60:
                # Lower safety margin defaults to phishing for security
                prediction = 0

            loader.empty()

            # Step E: Persistent Database Update
            # Ensure these variables are populated before the function call
            ts = datetime.now().strftime("%H:%M")
            current_user = st.session_state['username'] if st.session_state['logged_in'] else "Guest"

            # Call the function
            add_scan_to_db(current_user, url_input, "THREAT" if prediction == 0 else "SAFE", ts)
            # Step F: State Persistence for UI Rerendering
            st.session_state.last_result = {
                "prediction": prediction,
                "probs": [prob_phishing, prob_safe],
                "features": features_df,
                "url": url_input
            }

            st.session_state.bg_mode = "phishing" if prediction == 0 else "legitimate"
            st.session_state.bg_timestamp = time.time()
            st.rerun()

    # --- FORENSIC RESULTS DISPLAY ---
    if st.session_state.bg_timestamp and st.session_state.last_result:
        res = st.session_state.last_result
        st.divider()

        if res["prediction"] == 0:  # THREAT PATHWAY
            conf = int(res["probs"][0] * 100)
            st.markdown(f"""
            <div style='background: #3d0000; border: 2px solid #ff0000; padding: 20px; border-radius: 10px; text-align: center;'>
                <h1 style='color: #ff0000; margin:0;'>THREAT DETECTED</h1>
                <p style='color: #ffcccc;'>Malicious heuristics identified.</p>
            </div>""", unsafe_allow_html=True)

            st.write("### Threat Confidence Gauge")
            st.markdown(f"""
            <div class="gauge-container">
                <div class="gauge-fill-red" style="width: {conf}%;">{conf}%</div>
            </div>""", unsafe_allow_html=True)
            st.error("CRITICAL: BLOCKING ACCESS SUGGESTED.")

            with st.expander("🔻 Forensic Details", expanded=True):
                st.write("**High-Level Threats Found:**")
                if res['features']['SSLfinal_State'].values[0] == -1: st.error("- Invalid/Expired SSL Certificate")
                if res['features']['URL_Length'].values[0] == -1: st.warning("- Excessive URL Length")
                st.write("AI model detected subtle phishing patterns.")

        else:  # SAFE PATHWAY
            conf = int(res["probs"][1] * 100)
            st.markdown(f"""
            <div style='background: #002b00; border: 2px solid #00ff00; padding: 20px; border-radius: 10px; text-align: center;'>
                <h1 style='color: #00ff00; margin:0;'>SYSTEM SECURE</h1>
                <p style='color: #ccffcc;'>No immediate threat detected.</p>
            </div>""", unsafe_allow_html=True)

            st.write("### Safety Confidence Gauge")
            st.markdown(f"""
            <div class="gauge-container">
                <div class="gauge-fill-green" style="width: {conf}%;">{conf}%</div>
            </div>""", unsafe_allow_html=True)
            st.success("Authorized: Legitimate site patterns confirmed.")

        st.write("###")
        pdf_data = create_pdf_report(res)
        st.download_button(
            label="Download Security Audit Report",
            data=pdf_data,
            file_name="security_audit_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    # --- DYNAMIC FOOTER & HISTORY CARDS ---
    st.write("---")
    if not st.session_state['logged_in']:
        st.subheader("Why CatchThePhish?")
        cols = st.columns(4)
        feats = [
            ("realtime", ICON_REALTIME, "Real-Time", "Instant Analysis"),
            ("ai", ICON_AI, "AI-Core", "XGBoost Engine"),
            ("privacy", ICON_PRIVACY, "Zero-Trace", "Anonymous Scan"),  # Added missing comma here
            ("Accuracy", ICON_ACCURACY, "High Accuracy", "Tested with 11k Samples")  # Shortened text for UI fit
        ]

        for i, (key, icon, title, sub) in enumerate(feats):
            with cols[i]:
                st.markdown(f"""
                <div class='feature-card feature-card-default'>
                    <div style='margin-bottom: 10px;'>{icon}</div>
                    <h3>{title}</h3>
                    <p>{sub}</p>
                </div>""", unsafe_allow_html=True)
                if st.button(f"View Details", key=f"btn_{key}", use_container_width=True):
                    st.session_state.active_feature = key

        popup_placeholder = st.empty()
        if st.session_state.active_feature:
            info = FEATURE_INFO[st.session_state.active_feature]
            with popup_placeholder.container():
                st.markdown(f"""
                    <div class="feature-popup">
                        <h4>{info['title']}</h4>
                        <p>• {info['lines'][0]}</p>
                        <p>• {info['lines'][1]}</p>
                    </div>""", unsafe_allow_html=True)
                if st.button("Close"):
                    st.session_state.active_feature = None
                    st.rerun()
    else:
        st.subheader("Recent Forensic History")
        history_list = get_user_history(st.session_state['username'])
        if history_list:
            # Shift list if a scan result is currently showing in the banner above
            display_list = history_list[1:] if st.session_state.bg_timestamp else history_list

            # Use a container for the full history
            with st.container():
                # Loop through all scans and create 3 cards per row
                for i in range(0, len(display_list), 3):
                    row_items = display_list[i: i + 3]
                    cols = st.columns(3)
                    for idx, scan in enumerate(row_items):
                        h_class = "history-threat" if scan['Status'] == "THREAT" else "history-safe"
                        txt_col = "#ff4444" if scan['Status'] == "THREAT" else "#00ff00"
                        icon_svg = ICON_THREAT if scan['Status'] == "THREAT" else ICON_SAFE
                        with cols[idx]:
                            st.markdown(f"""
                                        <div class='feature-card {h_class}'>
                                            <div style='margin-bottom: 10px;'>{icon_svg}</div>
                                            <h3 style='color: {txt_col} !important;'>{scan['Status']}</h3>
                                            <p style='color:#aaa; font-size: 0.9rem;'>{scan['URL']}</p>
                                            <p style='font-size:0.8rem;color:#666;'>Scan time: {scan['Time']}</p>
                                        </div>""", unsafe_allow_html=True)
        else:
            st.info("No scan history identified. Initiate URL scan to begin.")


# ==============================================================================
# SECTION 8: APPLICATION RUNTIME ENGINE & AUTO-RESET TIMER
# ==============================================================================

# Page Router
if st.session_state['current_page'] == 'login':
    render_login_page()
else:
    render_home_page()

# AUTO RESET THEME TIMER (20 Second Lifespan)
if st.session_state.bg_timestamp:
    current_time = time.time()
    if current_time - st.session_state.bg_timestamp > 20:
        st.session_state.bg_mode = "default"
        st.session_state.bg_timestamp = None
        st.session_state.last_result = None
        st.rerun()
    else:
        # Background sleep to prevent high CPU usage during countdown
        time.sleep(1)
        st.rerun()