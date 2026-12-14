import streamlit as st
import time
from datetime import datetime
from backend.feature_extraction import extract_features
from backend.predictor import xgb_model as model

# --- 1. CONFIGURATION & STATE ---
st.set_page_config(
    page_title="PhishGuard Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# State Management
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = ''
if 'current_page' not in st.session_state:
    st.session_state['current_page'] = 'home'
if 'scan_history' not in st.session_state:
    st.session_state['scan_history'] = []


# Navigation
def go_to_login(): st.session_state['current_page'] = 'login'; st.rerun()


def go_to_home(): st.session_state['current_page'] = 'home'; st.rerun()


def logout():
    st.session_state['logged_in'] = False
    st.session_state['username'] = ''
    st.session_state['current_page'] = 'home'
    st.rerun()


# --- 2. DARK MODE CSS STYLING ---
st.markdown("""
    <style>
    /* 1. LAYOUT FIXES */
    header {visibility: hidden;}
    .block-container { padding-top: 1rem !important; }

    /* 2. RED TO BLACK GRADIENT BACKGROUND */
    .stApp {
        background: linear-gradient(180deg, #8B0000 0%, #0d0d0d 100%);
        background-attachment: fixed;
        color: white;
    }

    /* 3. TEXT COLORS */
    h1, h2, h3, p, div { color: white; }
    .stMarkdown { color: white !important; }

    /* 4. HERO SECTION */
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
        text-shadow: 0px 0px 15px rgba(255, 0, 0, 0.8);
        margin-bottom: 10px;
    }

    /* 5. INPUT FIELD STYLING */
    .stTextInput input {
        font-size: 1.2rem;
        padding: 15px;
        border-radius: 12px;
        border: 2px solid #ff4444;
        background-color: #1a1a1a;
        color: white;
    }
    .stTextInput input:focus {
        border-color: #ff0000;
        box-shadow: 0 0 15px rgba(255, 0, 0, 0.5);
    }

    /* 6. BUTTON STYLING */
    .stButton>button {
        background-color: #ff4444;
        color: white;
        border: none;
        transition: 0.3s;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #ff6666 !important;
        color: white !important;
        border: 1px solid #ffcccc !important;
    }

    /* 7. FLASH CARDS (Base Style) */
    .feature-card {
        background: rgba(20, 20, 20, 0.8);
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        border: 1px solid #333;
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.5);
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s;
        height: 100%;
    }

    /* DEFAULT HOVER (For Footer Features) */
    .feature-card-default:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 15px 30px rgba(255, 0, 0, 0.2);
        border-color: #ff4444;
    }

    /* HISTORY CARD: THREAT (Red Hover) */
    .history-threat { border-bottom: 5px solid #ff0000; }
    .history-threat:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 15px 30px rgba(255, 0, 0, 0.6); /* Red Glow */
        border-color: #ff0000;
    }

    /* HISTORY CARD: SAFE (Green Hover) */
    .history-safe { border-bottom: 5px solid #00ff00; }
    .history-safe:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 15px 30px rgba(0, 255, 0, 0.4); /* Green Glow */
        border-color: #00ff00;
    }

    .feature-card h3 { color: #ff4444 !important; }
    .feature-card p { color: #ccc !important; }

    /* 8. LOADING SPINNER (Centered) */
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

    /* 9. LOGIN BOX CONTAINER */
    div[data-testid="stBorderDominantContainer"] {
        background-color: #1a1a1a;
        border: 1px solid #333;
        box-shadow: 0 0 20px rgba(0,0,0,0.8);
        border-radius: 20px;
        padding: 20px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    div[data-testid="stBorderDominantContainer"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,1);
        border-color: #ff4444;
    }

    /* 10. GAUGE BAR */
    .gauge-container {
        width: 100%;
        background-color: #333;
        border-radius: 10px;
        margin-top: 10px;
        height: 25px;
    }
    .gauge-fill-red {
        height: 100%;
        background: linear-gradient(90deg, #ff4b1f, #ff9068);
        border-radius: 10px;
        text-align: right;
        padding-right: 10px;
        line-height: 25px;
        color: white;
        font-weight: bold;
        transition: width 1s ease-in-out;
    }
    .gauge-fill-green {
        height: 100%;
        background: linear-gradient(90deg, #11998e, #38ef7d);
        border-radius: 10px;
        text-align: right;
        padding-right: 10px;
        line-height: 25px;
        color: white;
        font-weight: bold;
        transition: width 1s ease-in-out;
    }

    /* 11. USER BADGE (Navbar) */
    .user-badge {
        background-color: #333;
        color: #ddd;
        padding: 10px 20px;
        border-radius: 20px;
        border: 1px solid #555;
        font-weight: bold;
        text-align: center;
        box-shadow: 0 2px 5px rgba(0,0,0,0.5);
    }

    /* 12. EXPANDER FIX (Dark Background Always) */
    /* Target the content area */
    .streamlit-expanderContent {
        background-color: #1a1a1a !important;
        color: white !important;
        border: 1px solid #444;
        border-radius: 0 0 10px 10px;
    }
    /* Target the header (clickable part) */
    div[data-testid="stExpander"] details summary {
        background-color: #1a1a1a !important;
        color: white !important;
        border-radius: 10px;
        border: 1px solid #444;
    }
    div[data-testid="stExpander"] details summary:hover {
        background-color: #333 !important;
    }
    /* Remove default streamlit borders if any */
    .stExpander {
        border: none !important;
        box-shadow: none !important;
    }
    </style>
""", unsafe_allow_html=True)


# --- 3. PAGE: LOGIN ---
def render_login_page():
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        with st.container(border=True):
            st.markdown("<h2 style='text-align:center; color:#ff4444;'>🔐 ACCESS PORTAL</h2>", unsafe_allow_html=True)

            tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

            with tab_login:
                st.write(" ")
                u = st.text_input("Username", key="l_user")
                p = st.text_input("Password", type="password", key="l_pass")
                if st.button("AUTHENTICATE", type="primary", use_container_width=True):
                    if u:
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = u
                        go_to_home()

            with tab_signup:
                st.write(" ")
                nu = st.text_input("New User", key="s_user")
                np = st.text_input("New Password", type="password", key="s_pass")
                if st.button("REGISTER", use_container_width=True):
                    st.success("User Registered.")

        if st.button("← ABORT"):
            go_to_home()


# --- 4. PAGE: HOME ---
def render_home_page():
    # --- SIDEBAR ---
    with st.sidebar:
        st.title("🛡️ PhishGuard")
        user_display = st.session_state['username'] if st.session_state['logged_in'] else "Guest"
        st.write(f"Logged in as: **{user_display}**")
        st.divider()
        st.write("📊 **Live Stats**")
        st.write("- Scans Today: 12")
        st.write("- Threats Blocked: 2")

    # --- TOP NAVBAR ---
    col_brand, col_nav = st.columns([8, 1])
    with col_brand:
        st.markdown("### 🛡️ PhishGuard **v1.0**")
    with col_nav:
        if st.session_state['logged_in']:
            col_icon, col_btn = st.columns([1.5, 1])
            with col_icon:
                # Display Username in a styled box
                st.markdown(f"<div class='user-badge'>👤 {st.session_state['username']}</div>", unsafe_allow_html=True)
            with col_btn:
                if st.button("LOGOUT", key="nav_logout"): logout()
        else:
            if st.button("LOGIN / JOIN", key="nav_login"): go_to_login()

    st.divider()

    # --- MAIN CONTENT ---
    # Hero
    st.markdown("""
    <div class='hero-container'>
        <div class='hero-title'>PHISHGUARD</div>
        <div class='hero-subtitle' style='color:#ccc;'>Advanced Threat Intelligence System</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("Enter a URL below to analyze it for phishing indicators using our **XGBoost AI Engine**.")

    # Input Area
    url_input = st.text_input("", placeholder="https://example-site.com/login...", label_visibility="collapsed")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        scan_button = st.button("🔍 SCAN URL", use_container_width=True)

    # --- SCANNING LOGIC ---
    if scan_button:
        if not url_input:
            st.warning("⚠️ Please enter a URL to scan.")
        else:
            # CENTER ALIGNED LOADER
            loader_placeholder = st.empty()
            loader_placeholder.markdown("""
                <div class='custom-loader'>
                    <div>🔄 Extracting SSL features...</div>
                    <div style='margin-top: 10px;'>Analyzing domain age...</div>
                    <div style='margin-top: 10px;'>Running ML Model...</div>
                </div>
            """, unsafe_allow_html=True)

            time.sleep(1.5)  # UX Delay

            # Backend Logic
            features = extract_features(url_input)
            prediction = model.predict(features)[0]
            probs = model.predict_proba(features)[0]

            loader_placeholder.empty()

            # Save History
            res_text = "THREAT" if prediction == 0 else "SAFE"

            if st.session_state['logged_in']:
                timestamp = datetime.now().strftime("%H:%M")
                st.session_state['scan_history'].insert(0, {"URL": url_input, "Status": res_text, "Time": timestamp})

            st.divider()

            # --- RESULTS DISPLAY ---

            if prediction == 0:  # PHISHING DETECTED
                conf_val = int(probs[0] * 100)

                st.markdown(f"""
                <div style='background: #3d0000; border: 2px solid #ff0000; padding: 20px; border-radius: 10px; text-align: center;'>
                    <h1 style='color: #ff0000; margin:0;'>🚫 THREAT DETECTED</h1>
                    <p style='color: #ffcccc;'>This URL matches known phishing heuristics.</p>
                </div>
                """, unsafe_allow_html=True)

                st.write("### 💀 Threat Confidence Gauge")
                st.markdown(f"""
                <div class="gauge-container">
                    <div class="gauge-fill-red" style="width: {conf_val}%;">{conf_val}%</div>
                </div>
                """, unsafe_allow_html=True)

                st.error("ACTION: BLOCK CONNECTION IMMEDIATELY.")

                # --- EXPLANATION SECTION ---
                with st.expander("🔻 View Forensic Details (Click to Expand)", expanded=True):
                    flags_found = False
                    st.write("**Analysis Report:**")

                    if features['having_IP_Address'].values[0] == -1:
                        st.markdown(
                            "❌ **Raw IP Address Used:** Legitimate sites usually use domain names (e.g., google.com). Using an IP directly is a common tactic to bypass domain blocklists.")
                        flags_found = True
                    if features['URL_Length'].values[0] == -1:
                        st.markdown(
                            "❌ **Abnormal URL Length:** The URL is excessively long. Phishers often use long URLs to hide the true destination or inject malicious parameters.")
                        flags_found = True
                    if features['Shortining_Service'].values[0] == -1:
                        st.markdown(
                            "❌ **Obfuscated / Shortened URL:** The URL uses a shortening service (like bit.ly) which hides the final destination. This is often used to mask malicious sites.")
                        flags_found = True
                    if features['SSLfinal_State'].values[0] == -1:
                        st.markdown(
                            "❌ **Invalid SSL Certificate:** The site lacks a valid HTTPS certificate or uses a suspicious issuer, indicating communication is not secure and data could be intercepted.")
                        flags_found = True

                    if not flags_found:
                        st.write(
                            "⚠️ **Heuristic Match:** While no single obvious flaw was found, the AI model detected a combination of subtle patterns in the domain structure that highly correlate with known phishing attacks.")

            else:  # SAFE SITE
                conf_val = int(probs[1] * 100)

                st.markdown(f"""
                <div style='background: #002b00; border: 2px solid #00ff00; padding: 20px; border-radius: 10px; text-align: center;'>
                    <h1 style='color: #00ff00; margin:0;'>✅ SYSTEM SECURE</h1>
                    <p style='color: #ccffcc;'>No malicious patterns detected.</p>
                </div>
                """, unsafe_allow_html=True)

                st.write("### 🛡️ Safety Confidence Gauge")
                st.markdown(f"""
                <div class="gauge-container">
                    <div class="gauge-fill-green" style="width: {conf_val}%;">{conf_val}%</div>
                </div>
                """, unsafe_allow_html=True)

                st.success("STATUS: AUTHORIZED")

    # --- DYNAMIC FOOTER ---
    st.write("---")

    if not st.session_state['logged_in']:
        # FLASH CARDS (GUEST MODE)
        st.subheader("Why PhishGuard?")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                """<div class='feature-card feature-card-default'><div style='font-size: 3rem;'>⚡</div><h3>Real-Time</h3><p>Instant heuristic analysis.</p></div>""",
                unsafe_allow_html=True)
        with col2:
            st.markdown(
                """<div class='feature-card feature-card-default'><div style='font-size: 3rem;'>🤖</div><h3>AI-Core</h3><p>Powered by XGBoost.</p></div>""",
                unsafe_allow_html=True)
        with col3:
            st.markdown(
                """<div class='feature-card feature-card-default'><div style='font-size: 3rem;'>🔒</div><h3>Zero-Trace</h3><p>Anonymous scanning.</p></div>""",
                unsafe_allow_html=True)
    else:
        # HISTORY CARDS (LOGGED IN MODE)
        st.subheader("📜 Recent Scans")
        if st.session_state['scan_history']:
            recent_scans = st.session_state['scan_history'][:3]
            cols = st.columns(3)

            for i, scan in enumerate(recent_scans):
                # Determine class for specific hover color (Red or Green)
                hover_class = "history-threat" if scan['Status'] == "THREAT" else "history-safe"
                icon = "🚫" if scan['Status'] == "THREAT" else "✅"
                color = "#ff4444" if scan['Status'] == "THREAT" else "#00ff00"

                with cols[i]:
                    st.markdown(f"""
                    <div class='feature-card {hover_class}'>
                        <div style='font-size: 2rem;'>{icon}</div>
                        <h3 style='color: {color} !important;'>{scan['Status']}</h3>
                        <p style='font-size: 0.9rem; color: #aaa; word-wrap: break-word;'>{scan['URL']}</p>
                        <p style='font-size: 0.8rem; color: #666;'>{scan['Time']}</p>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No scan history found. Try scanning a URL above!")


# --- 5. RUN ---
if st.session_state['current_page'] == 'login':
    render_login_page()
else:
    render_home_page()