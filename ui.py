import os
import requests
import streamlit as st

st.set_page_config(
    page_title="EmailGuard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Cleanly resolve backend URL without triggering Streamlit's missing-secrets banner
DEFAULT_BACKEND_URL = "http://127.0.0.1:8000"
BACKEND_URL = os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL).strip().rstrip("/")
if os.path.exists(".streamlit/secrets.toml") or os.path.exists(
    os.path.expanduser("~/.streamlit/secrets.toml")
):
    try:
        BACKEND_URL = st.secrets.get("BACKEND_URL", BACKEND_URL).strip().rstrip("/")
    except Exception:
        pass

# Initialize session state
if "stats" not in st.session_state:
    st.session_state.stats = {"total": 0, "safe": 0, "phishing": 0}
if "history" not in st.session_state:
    st.session_state.history = []
if "subject_input" not in st.session_state:
    st.session_state.subject_input = ""
if "body_input" not in st.session_state:
    st.session_state.body_input = ""

# Check API health silently
api_online = False
try:
    h = requests.get(f"{BACKEND_URL}/health", timeout=2)
    api_online = h.status_code == 200
except Exception:
    api_online = False

# Custom CSS: Dark Glassmorphism + Smooth Animations
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Ambient dark gradient background */
    .stApp {
        background:
            radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.14), transparent 36%),
            radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.16), transparent 38%),
            radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.10), transparent 40%),
            #060b16;
        color: #f8fafc;
    }

    /* Hide default Streamlit chrome for a cleaner app look */
    #MainMenu, footer, header {visibility: hidden;}

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(16px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulseDot {
        0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
        50% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    }

    @keyframes shimmer {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }

    /* Hero Glass Header */
    .hero-card {
        background: rgba(15, 23, 42, 0.58);
        backdrop-filter: blur(22px) saturate(160%);
        -webkit-backdrop-filter: blur(22px) saturate(160%);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 22px;
        padding: 28px 34px;
        margin-bottom: 22px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.42);
        animation: fadeInUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
    }

    .hero-badge {
        display: inline-block;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #7dd3fc;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.3);
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }

    .hero-title {
        font-size: 36px;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #ffffff, #93c5fd);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-sub {
        color: #94a3b8;
        font-size: 15px;
        margin: 6px 0 0 0;
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 600;
        background: rgba(15, 23, 42, 0.7);
        border: 1px solid rgba(148, 163, 184, 0.25);
    }

    .dot-online {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #10b981;
        animation: pulseDot 2s infinite;
    }

    .dot-offline {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #ef4444;
    }

    /* Stat Cards */
    .stat-card {
        background: rgba(15, 23, 42, 0.52);
        backdrop-filter: blur(18px);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 18px 20px;
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: fadeInUp 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .stat-card:hover {
        transform: translateY(-4px);
        border-color: rgba(96, 165, 250, 0.45);
        box-shadow: 0 12px 30px rgba(37, 99, 235, 0.16);
    }

    .stat-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-bottom: 6px;
    }

    .stat-value {
        font-size: 28px;
        font-weight: 800;
        color: #f8fafc;
        line-height: 1;
    }

    /* Glass Panel */
    .glass-panel {
        background: rgba(15, 23, 42, 0.55);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 18px;
        padding: 20px 22px;
        margin-bottom: 16px;
        animation: fadeInUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .panel-title {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #7dd3fc;
        margin-bottom: 12px;
    }

    /* Inputs */
    .stTextInput input, .stTextArea textarea {
        background: rgba(15, 23, 42, 0.72) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 12px !important;
        color: #f8fafc !important;
        font-size: 15px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18) !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: transform 0.18s ease, box-shadow 0.2s ease, background 0.2s ease !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb, #38bdf8) !important;
        border: none !important;
        color: #ffffff !important;
        padding: 12px 24px !important;
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.35) !important;
    }

    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 12px 30px rgba(56, 189, 248, 0.45) !important;
    }

    /* Result Card */
    .result-card {
        border-radius: 18px;
        padding: 22px 24px;
        margin-top: 16px;
        animation: fadeInUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
        backdrop-filter: blur(20px);
    }

    .result-safe {
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.42);
    }

    .result-danger {
        background: rgba(239, 68, 68, 0.13);
        border: 1px solid rgba(239, 68, 68, 0.45);
    }

    .result-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
    }

    .result-badge {
        font-size: 18px;
        font-weight: 700;
    }

    .risk-number {
        font-size: 32px;
        font-weight: 800;
    }

    .bar-track {
        width: 100%;
        height: 10px;
        background: rgba(255, 255, 255, 0.08);
        border-radius: 999px;
        overflow: hidden;
    }

    .bar-fill-safe {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #10b981, #34d399);
        transition: width 0.8s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .bar-fill-danger {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #f97316, #ef4444);
        transition: width 0.8s cubic-bezier(0.22, 1, 0.36, 1);
    }

    .history-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(148, 163, 184, 0.12);
        margin-bottom: 8px;
        font-size: 13px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Hero Header ---
status_html = (
    '<div class="status-pill"><span class="dot-online"></span><span style="color:#6ee7b7;">API Connected</span></div>'
    if api_online
    else '<div class="status-pill"><span class="dot-offline"></span><span style="color:#fca5a5;">API Offline</span></div>'
)

st.markdown(
    f"""
    <div class="hero-card">
        <div>
            <div class="hero-badge">Real-Time NLP Email Shield</div>
            <h1 class="hero-title">EmailGuard AI</h1>
            <p class="hero-sub">Detect phishing, spoofing, and spam emails instantly with TF-IDF & Logistic Regression.</p>
        </div>
        {status_html}
    </div>
    """,
    unsafe_allow_html=True,
)

# --- KPI Stat Row ---
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Total Scans</div><div class="stat-value">{st.session_state.stats["total"]}</div></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Safe Emails</div><div class="stat-value" style="color:#34d399;">{st.session_state.stats["safe"]}</div></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Flagged Threats</div><div class="stat-value" style="color:#f87171;">{st.session_state.stats["phishing"]}</div></div>',
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        '<div class="stat-card"><div class="stat-label">Model Accuracy</div><div class="stat-value" style="color:#7dd3fc;">99.2%</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# --- Main Two-Column Layout ---
left, right = st.columns([1.45, 1], gap="large")

with left:
    st.markdown("#### 📨 Scan an Email")

    # Quick Sample Buttons for live demos
    s1, s2, s3 = st.columns(3)
    if s1.button("Load Phishing Sample", use_container_width=True):
        st.session_state.subject_input = "Urgent: Verify your bank account immediately"
        st.session_state.body_input = (
            "Dear customer, your account has been suspended due to unusual activity. "
            "Click here within 24 hours to verify your password and avoid permanent closure."
        )
    if s2.button("Load Safe Sample", use_container_width=True):
        st.session_state.subject_input = "Weekly project sync tomorrow at 10 AM"
        st.session_state.body_input = (
            "Hi team, just a quick reminder that we have our weekly sync tomorrow morning "
            "in Conference Room B to review the sprint progress and upcoming deadlines."
        )
    if s3.button("Clear", use_container_width=True):
        st.session_state.subject_input = ""
        st.session_state.body_input = ""

    subject = st.text_input(
        "Email Subject",
        key="subject_input",
        placeholder="e.g., Urgent: Verify your bank account now",
    )
    body = st.text_area(
        "Email Body",
        key="body_input",
        height=190,
        placeholder="Paste the email content here to analyze for phishing or spam signals...",
    )

    if st.button("Scan Email", type="primary", use_container_width=True):
        if not body.strip():
            st.warning("Please paste an email body to scan.")
        else:
            with st.spinner("Analyzing email patterns..."):
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/predict",
                        json={"subject": subject, "body": body},
                        timeout=30,
                    )
                    res.raise_for_status()
                    data = res.json()

                    risk = float(data["risk_score"])
                    is_phish = bool(data["is_phishing"])

                    # Update stats & history
                    st.session_state.stats["total"] += 1
                    if is_phish:
                        st.session_state.stats["phishing"] += 1
                    else:
                        st.session_state.stats["safe"] += 1

                    preview = (subject.strip() or body.strip())[:36]
                    st.session_state.history.insert(
                        0, {"label": preview, "risk": risk, "phishing": is_phish}
                    )
                    st.session_state.history = st.session_state.history[:5]

                    # Render animated result card
                    card_cls = "result-danger" if is_phish else "result-safe"
                    bar_cls = "bar-fill-danger" if is_phish else "bar-fill-safe"
                    badge_txt = "🚨 Phishing / Spam Detected" if is_phish else "✅ Looks Legitimate"
                    color = "#f87171" if is_phish else "#34d399"
                    width = max(min(risk, 100.0), 2.0)

                    st.markdown(
                        f"""
                        <div class="result-card {card_cls}">
                            <div class="result-header">
                                <span class="result-badge" style="color:{color};">{badge_txt}</span>
                                <span class="risk-number" style="color:{color};">{risk:.1f}%</span>
                            </div>
                            <div class="bar-track">
                                <div class="{bar_cls}" style="width:{width}%;"></div>
                            </div>
                            <div style="margin-top:10px; font-size:13px; color:#cbd5e1;">
                                Risk probability computed by the CEAS_08-trained NLP classifier.
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                except Exception as e:
                    st.error(f"Could not connect to backend API at `{BACKEND_URL}`.\nError: {e}")

with right:
    st.markdown(
        """
        <div class="glass-panel">
            <div class="panel-title">What EmailGuard Analyzes</div>
            <div style="font-size:14px; color:#cbd5e1; line-height:1.7;">
                • <b>Urgency & Pressure:</b> Threats, deadlines, account suspensions<br>
                • <b>Credential Traps:</b> Requests for passwords, OTPs, or logins<br>
                • <b>N-gram Patterns:</b> 10,000 weighted TF-IDF word combinations<br>
                • <b>Dataset:</b> Balanced CEAS_08 real-world email corpus<br>
                • <b>Backend:</b> FastAPI real-time inference engine
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history_html = '<div class="glass-panel"><div class="panel-title">Recent Scans</div>'
    if not st.session_state.history:
        history_html += '<div style="font-size:13px; color:#64748b;">No emails scanned yet. Try one of the sample buttons!</div>'
    else:
        for item in st.session_state.history:
            c = "#f87171" if item["phishing"] else "#34d399"
            history_html += (
                f'<div class="history-item">'
                f'<span style="color:#e2e8f0;">{item["label"]}...</span>'
                f'<span style="color:{c}; font-weight:700;">{item["risk"]:.1f}%</span>'
                f'</div>'
            )
    history_html += "</div>"
    st.markdown(history_html, unsafe_allow_html=True)
