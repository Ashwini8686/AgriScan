
import streamlit as st


def apply_custom_css():

    st.markdown(
        """
        <style>

        /* ===== MAIN BACKGROUND ===== */

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: #E8F5FC;
            color: #294A3A;
        }

        [data-testid="stHeader"] {
            background-color: #E8F5FC;
        }

        /* ===== MAIN TEXT ===== */

        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label {
            color: #294A3A;
        }

        h1, h2, h3, h4 {
            color: #285C45 !important;
        }

        /* ===== SIDEBAR ===== */

        [data-testid="stSidebar"] {
            background-color: #DCEDE2;
            border-right: 1px solid #BBD8C5;
        }

        [data-testid="stSidebar"] * {
            color: #285C45;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label {
            color: #285C45 !important;
            font-weight: 600;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label p {
            color: #285C45 !important;
        }

        /* ===== BRAND ===== */

        .agri-brand {
            font-size: 29px;
            font-weight: 800;
            color: #285C45;
            margin-bottom: 3px;
        }

        .agri-subtitle {
            color: #557967;
            font-size: 10px;
            letter-spacing: 1.3px;
        }

        /* ===== METRIC CARDS ===== */

        .agri-card {
            background: #D8ECF5;
            border: 1px solid #BDDCEB;
            border-radius: 15px;
            padding: 20px;
            min-height: 115px;
        }

        .agri-card-label {
            color: #456A7B;
            font-size: 13px;
            margin-bottom: 8px;
        }

        .agri-card-value {
            color: #285C45;
            font-size: 28px;
            font-weight: 750;
        }

        .agri-card-note {
            color: #456A7B;
            font-size: 12px;
            margin-top: 5px;
        }

        /* ===== SECTION TITLES ===== */

        .agri-section-title {
            color: #285C45;
            font-size: 22px;
            font-weight: 750;
            margin-top: 22px;
            margin-bottom: 14px;
        }

        /* ===== RESULT CARD ===== */

        .agri-result {
            background: #DCEDE2;
            border: 1px solid #BBD8C5;
            border-radius: 15px;
            padding: 20px;
        }

        /* ===== BUTTONS ===== */

        div.stButton > button[kind="primary"] {
            background: #285C45;
            border: 1px solid #285C45;
            color: #FFFFFF !important;
            border-radius: 10px;
            font-weight: 650;
        }

        div.stButton > button[kind="primary"]:hover {
            background: #397454;
            border-color: #397454;
            color: #FFFFFF !important;
        }

        /* ===== FILE UPLOADER ===== */

        [data-testid="stFileUploader"] {
            background: #D8ECF5;
            border: 1px solid #BDDCEB;
            border-radius: 12px;
            padding: 10px;
        }

        /* ===== INFO AND WARNING BOXES ===== */

        [data-testid="stAlert"] {
            border-radius: 12px;
        }

        /* ===== DATAFRAMES ===== */

        [data-testid="stDataFrame"] {
            border: 1px solid #BDDCEB;
            border-radius: 10px;
        }

        /* ===== DIVIDERS ===== */

        hr {
            border-color: #BDD8C8;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


def render_brand():

    st.sidebar.markdown(
        """
        <div class="agri-brand">AgriScan</div>
        <div class="agri-subtitle">
            APPLE LEAF DISEASE DETECTION
        </div>
        """,
        unsafe_allow_html=True
    )


def render_page_header(title, subtitle):

    st.markdown(f"# {title}")

    st.markdown(
        f"<p style='color:#456A7B; margin-top:-10px'>"
        f"{subtitle}</p>",
        unsafe_allow_html=True
    )


def metric_card(label, value, note=""):

    st.markdown(
        f"""
        <div class="agri-card">
            <div class="agri-card-label">{label}</div>
            <div class="agri-card-value">{value}</div>
            <div class="agri-card-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title):

    st.markdown(
        f"<div class='agri-section-title'>{title}</div>",
        unsafe_allow_html=True
    )
