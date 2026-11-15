
import streamlit as st


def apply_custom_css():
    st.markdown(
        """
        <style>
        :root {
            --agri-green: #174D36;
            --agri-green-light: #EAF3ED;
            --agri-text: #18352A;
        }

        .stApp {
            background-color: #F7FAF7;
        }

        [data-testid="stSidebar"] {
            background-color: #EDF4EF;
            border-right: 1px solid #DCE8DF;
        }

        [data-testid="stSidebar"] * {
            color: #18352A;
        }

        .agri-brand {
            font-size: 25px;
            font-weight: 800;
            color: #174D36;
            margin-bottom: 0;
        }

        .agri-subtitle {
            color: #6A8173;
            font-size: 11px;
            letter-spacing: 1.2px;
            margin-top: 0;
        }

        .agri-card {
            background: white;
            border: 1px solid #E0EAE2;
            border-radius: 14px;
            padding: 20px;
            min-height: 110px;
        }

        .agri-card-label {
            color: #718477;
            font-size: 13px;
            margin-bottom: 8px;
        }

        .agri-card-value {
            color: #174D36;
            font-size: 27px;
            font-weight: 750;
        }

        .agri-card-note {
            color: #7B8E81;
            font-size: 12px;
            margin-top: 5px;
        }

        .agri-section-title {
            color: #174D36;
            font-size: 20px;
            font-weight: 700;
            margin-top: 12px;
        }

        .agri-result {
            background: #EAF3ED;
            border: 1px solid #C9DECE;
            border-radius: 14px;
            padding: 20px;
        }

        div.stButton > button[kind="primary"] {
            background: #174D36;
            border: 1px solid #174D36;
            color: white;
            border-radius: 9px;
            font-weight: 650;
        }

        div.stButton > button[kind="primary"]:hover {
            background: #236746;
            border-color: #236746;
            color: white;
        }

        h1, h2, h3 {
            color: #174D36;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def render_brand():
    st.sidebar.markdown(
        """
        <div class="agri-brand">🌿 AgriScan</div>
        <div class="agri-subtitle">APPLE LEAF DISEASE DETECTION</div>
        """,
        unsafe_allow_html=True
    )


def render_page_header(title, subtitle):
    st.markdown(f"# {title}")
    st.markdown(
        f"<p style='color:#718477; margin-top:-10px'>{subtitle}</p>",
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
