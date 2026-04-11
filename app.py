import streamlit as st
import os
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db

st.set_page_config(
    page_title="Trading Journal - MNQ1",
    page_icon="📈",
    layout="wide"
)

init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"],
[data-testid="stMain"], .main, .block-container {
    font-family: 'JetBrains Mono', 'Courier New', monospace !important;
    background-color: #0d0d0d !important;
    color: #e0e0e0 !important;
}

span.material-icons,
span.material-icons-outlined,
span.material-icons-round,
span.material-icons-sharp,
span.material-icons-two-tone {
    font-family: 'Material Icons' !important;
}

span.material-symbols-rounded,
span.material-symbols-outlined,
span.material-symbols-sharp,
span.material-symbols {
    font-family: 'Material Symbols Rounded' !important;
    font-variation-settings: 'FILL' 0, 'wght' 500, 'GRAD' 0, 'opsz' 24;
}

[data-testid="stSidebarCollapseButton"] span,
[data-testid="stSidebarCollapseButton"] i {
    font-family: 'Material Symbols Rounded' !important;
}

[data-testid="stSidebar"] {
    background-color: #0a0a0a !important;
    border-right: 1px solid #1a1a1a !important;
}

[data-testid="stSidebar"] * {
    color: #e0e0e0 !important;
    font-family: 'JetBrains Mono', monospace !important;
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1400px !important;
}

h1 { color: #00ff88 !important; font-size: 28px !important; }
h2 { color: #00ff88 !important; font-size: 22px !important; }
h3 { color: #7c6af7 !important; font-size: 18px !important; }

.section-header {
    background: linear-gradient(90deg, #1a1a2e, #16213e) !important;
    border-left: 3px solid #00ff88 !important;
    padding: 8px 16px !important;
    border-radius: 0 8px 8px 0 !important;
    margin: 16px 0 12px 0 !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 2px !important;
    color: #00ff88 !important;
}

.section-header-purple {
    border-left-color: #7c6af7 !important;
    color: #7c6af7 !important;
    background: linear-gradient(90deg, #1a1a2e, #0d0d1e) !important;
}

.section-header-amber {
    border-left-color: #f0a500 !important;
    color: #f0a500 !important;
    background: linear-gradient(90deg, #1e1a00, #0d0d0d) !important;
}

.section-header-red {
    border-left-color: #ff4444 !important;
    color: #ff4444 !important;
    background: linear-gradient(90deg, #1e0000, #0d0d0d) !important;
}

div[data-testid="stMetricValue"] {
    color: #00ff88 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 24px !important;
}

div[data-testid="stMetricLabel"] {
    color: #666666 !important;
    font-size: 11px !important;
    letter-spacing: 1px !important;
}

div[data-testid="stSelectbox"] > div > div {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    color: #e0e0e0 !important;
    border-radius: 8px !important;
}

div[data-testid="stSelectbox"] > div > div:hover {
    border-color: #00ff88 !important;
}

div[data-testid="stTextArea"] textarea {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    color: #e0e0e0 !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

div[data-testid="stNumberInput"] input {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    color: #00ff88 !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

div[data-testid="stFileUploader"] {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 12px !important;
}

div[data-testid="stDateInput"] input {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    color: #e0e0e0 !important;
    border-radius: 8px !important;
}

.stButton > button {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    color: #e0e0e0 !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    transition: all 0.2s !important;
}

.stButton > button:hover {
    border-color: #00ff88 !important;
    color: #00ff88 !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #00ff88, #00cc6a) !important;
    color: #000000 !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    border: none !important;
    height: 52px !important;
    font-size: 15px !important;
    letter-spacing: 1px !important;
}

.stButton > button[kind="primary"]:hover {
    box-shadow: 0 0 20px rgba(0,255,136,0.4) !important;
    color: #000000 !important;
}

.stButton > button[kind="secondary"] {
    border-color: #ff4444 !important;
    color: #ff4444 !important;
}

div[data-testid="stExpander"] {
    background-color: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
}

div[data-testid="stExpander"]:hover {
    border-color: #00ff88 !important;
}

[data-testid="stInfo"] {
    background-color: #0a1628 !important;
    border-color: #185FA5 !important;
    color: #e0e0e0 !important;
}

[data-testid="stSuccess"] {
    background-color: #003322 !important;
    border-color: #1D9E75 !important;
    color: #00ff88 !important;
}

[data-testid="stError"] {
    background-color: #1a0000 !important;
    border-color: #D85A30 !important;
    color: #ff4444 !important;
}

[data-testid="stWarning"] {
    background-color: #1a1000 !important;
    border-color: #BA7517 !important;
    color: #f0a500 !important;
}

hr {
    border-color: #1a1a1a !important;
}

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0d0d0d; }
::-webkit-scrollbar-thumb { background: #2a2a2a; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #00ff88; }

/* Tabs styling */
button[data-baseweb="tab"] {
    background-color: #1a1a1a !important;
    color: #e0e0e0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    border-radius: 8px 8px 0 0 !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #00ff88 !important;
    border-bottom: 2px solid #00ff88 !important;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📈 Trading Journal")
st.sidebar.markdown("---")

pagina = st.sidebar.radio(
    "Navigare",
    ["📝 Jurnal Zilnic", "📋 Istoric", "📊 Statistici", "💰 Capital"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Instrument:** MNQ1 / USTEC")
st.sidebar.markdown("**Sesiune:** NY Open")

if pagina == "📝 Jurnal Zilnic":
    from pages_modules import jurnal
    jurnal.show()

elif pagina == "📋 Istoric":
    from pages_modules import istoric
    istoric.show()

elif pagina == "📊 Statistici":
    from pages_modules import statistici
    statistici.show()

elif pagina == "💰 Capital":
    from pages_modules import capital
    capital.show()