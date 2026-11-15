
import streamlit as st

from app.components import apply_custom_css, render_brand

from app.views.overview import show_overview
from app.views.detection import show_detection
from app.views.history import show_history
from app.views.model_insights import show_model_insights
from app.views.about import show_about

from src.database import initialize_database


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AgriScan | Apple Leaf Disease Detection",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# INITIALIZATION
# --------------------------------------------------

apply_custom_css()
initialize_database()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

render_brand()

st.sidebar.divider()

st.sidebar.markdown("### Navigation")

pages = {
    "Overview": show_overview,
    "Disease Detection": show_detection,
    "Prediction History": show_history,
    "Model Insights": show_model_insights,
    "About AgriScan": show_about
}

selected_page = st.sidebar.radio(
    "Select a page",
    list(pages.keys()),
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.markdown(
    """
    **AgriScan**

    Machine Learning-Based Apple Leaf Disease Detection

    <small style="color:#718477;">Academic Project | 2026</small>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

pages[selected_page]()
