
from pathlib import Path

import streamlit as st
import plotly.io as pio

BASE_DIR = Path(__file__).resolve().parents[1]
APP_DIR = BASE_DIR / "app"

st.set_page_config(
    page_title="RECLAIM AI | Command Center",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Global Plotly default
pio.templates.default = "plotly_white"


# ==========================================================
# GLOBAL BLUE-WHITE THEME WITH TEXT CONTRAST
# ==========================================================

st.markdown(
    """
    <style>

    :root {
        --navy: #142D52;
        --dark-blue: #174B83;
        --blue: #2878C8;
        --light-blue: #EAF2FC;
        --page-bg: #F3F6FB;
        --white: #FFFFFF;
        --dark-text: #172033;
        --muted-text: #526078;
        --border: #DCE5F0;
    }

    /* =========================================
       MAIN PAGE
    ========================================= */

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: var(--page-bg) !important;
        color: var(--dark-text) !important;
    }

    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4,
    [data-testid="stMain"] h5 {
        color: var(--navy) !important;
        font-weight: 750 !important;
    }

    [data-testid="stMain"] p,
    [data-testid="stMain"] li,
    [data-testid="stMain"] label,
    [data-testid="stMain"] .stMarkdown {
        color: var(--dark-text);
    }

    /* =========================================
       DARK SIDEBAR
    ========================================= */

    [data-testid="stSidebar"] {
        background-color: var(--navy) !important;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] li,
    [data-testid="stSidebar"] div {
        color: var(--white);
    }

    [data-testid="stSidebarNav"] {
        background-color: var(--navy) !important;
    }

    [data-testid="stSidebarNav"] a,
    [data-testid="stSidebarNav"] a span {
        color: var(--white) !important;
    }

    [data-testid="stSidebarNav"] a:hover,
    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background-color: var(--blue) !important;
        color: var(--white) !important;
    }

    /* Sidebar light inputs */

    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea {
        background-color: var(--white) !important;
        color: var(--dark-text) !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] {
        background-color: var(--white) !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: var(--dark-text) !important;
    }

    /* =========================================
       DARK CUSTOM SECTIONS
    ========================================= */

    .dark-surface,
    .dark-surface h1,
    .dark-surface h2,
    .dark-surface h3,
    .dark-surface h4,
    .dark-surface p,
    .dark-surface span,
    .dark-surface label,
    .dark-surface li,
    .dark-surface strong {
        color: var(--white) !important;
    }

    .dark-surface {
        background-color: var(--navy) !important;
        padding: 18px;
        border-radius: 12px;
    }

    /* Light custom sections */

    .light-surface,
    .light-surface h1,
    .light-surface h2,
    .light-surface h3,
    .light-surface h4,
    .light-surface p,
    .light-surface span,
    .light-surface label,
    .light-surface li {
        color: var(--dark-text) !important;
    }

    .light-surface {
        background-color: var(--white) !important;
        padding: 18px;
        border-radius: 12px;
    }

    /* =========================================
       KPI CARDS
    ========================================= */

    [data-testid="stMetric"] {
        background-color: var(--white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 13px !important;
        padding: 18px !important;
        box-shadow: 0 3px 10px rgba(20,45,82,0.06);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: var(--muted-text) !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: var(--navy) !important;
    }

    [data-testid="stMetricDelta"] {
        color: var(--dark-blue) !important;
    }

    /* =========================================
       DARK MESSAGE / INSIGHT BARS
       White text for message content.
    ========================================= */

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] strong,
    [data-testid="stAlert"] li,
    [data-testid="stAlert"] label,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] span {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stAlert"] {
        border-radius: 10px !important;
    }

    /* =========================================
       DARK BUTTONS
    ========================================= */

    [data-testid="stMain"] .stButton button,
    [data-testid="stMain"] button[kind="primary"] {
        background-color: var(--dark-blue) !important;
        color: var(--white) !important;
        border: 1px solid var(--dark-blue) !important;
        border-radius: 8px !important;
        font-weight: 650 !important;
    }

    [data-testid="stMain"] .stButton button *,
    [data-testid="stMain"] button[kind="primary"] * {
        color: var(--white) !important;
    }

    [data-testid="stMain"] .stButton button:hover {
        background-color: var(--blue) !important;
        color: var(--white) !important;
    }

    /* =========================================
       LIGHT INPUTS
    ========================================= */

    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea {
        background-color: var(--white) !important;
        color: var(--dark-text) !important;
        border-color: #C9D6E6 !important;
    }

    [data-testid="stMain"] [data-baseweb="select"] {
        background-color: var(--white) !important;
    }

    [data-testid="stMain"] [data-baseweb="select"] * {
        color: var(--dark-text) !important;
    }

    /* =========================================
       TABS
    ========================================= */

    button[data-baseweb="tab"] {
        color: var(--dark-text) !important;
        font-weight: 700 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--dark-blue) !important;
        border-bottom-color: var(--blue) !important;
    }

    /* =========================================
       TABLES
    ========================================= */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background-color: var(--white) !important;
        color: var(--dark-text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }

    /* =========================================
       EXPANDERS
    ========================================= */

    [data-testid="stExpander"] {
        background-color: var(--white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary span {
        color: var(--navy) !important;
    }

    /* =========================================
       CAPTIONS AND DIVIDERS
    ========================================= */

    [data-testid="stCaptionContainer"] {
        color: var(--muted-text) !important;
    }

    hr {
        border-color: var(--border) !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# APPLICATION NAVIGATION
# ==========================================================

pages = [
    st.Page(
        APP_DIR / "command_center_home.py",
        title="Command Center",
        icon="🤖",
        default=True
    ),
    st.Page(
        APP_DIR / "dashboard.py",
        title="E-Commerce Analytics",
        icon="📊"
    ),
    st.Page(
        APP_DIR / "review_dashboard.py",
        title="Review Intelligence",
        icon="⭐"
    ),
    st.Page(
        APP_DIR / "business_impact_dashboard.py",
        title="Business Impact",
        icon="💰"
    ),
    st.Page(
        APP_DIR / "scenario_planner.py",
        title="Scenario Planner",
        icon="🧪"
    ),
    st.Page(
        APP_DIR / "agent_observability_dashboard.py",
        title="Agent Observability",
        icon="🧠"
    ),
    st.Page(
        APP_DIR / "agent_trace_dashboard.py",
        title="Agent Trace Explorer",
        icon="🔍"
    )
]

navigation = st.navigation(pages)
navigation.run()
