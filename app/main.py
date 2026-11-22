import streamlit as st
from app.components import apply_theme
from app.views import overview,detection,history,model_insights,about

st.set_page_config(page_title="AgriScan | Apple Leaf Intelligence",page_icon="🌿",layout="wide",initial_sidebar_state="expanded")
apply_theme()

pages={"Overview":("⌂",overview.show),"Disease Diagnosis":("◎",detection.show),"Scan History":("▤",history.show),"Model Insights":("◫",model_insights.show),"About AgriScan":("ⓘ",about.show)}

if "agriscan_page" not in st.session_state:
    st.session_state.agriscan_page="Overview"

with st.sidebar:
    st.markdown("<h2 style='color:#7FE0B0'>✿ AgriScan</h2><small>APPLE LEAF INTELLIGENCE</small>",unsafe_allow_html=True)
    st.divider()
    for name,(icon,_) in pages.items():
        if st.button(f"{icon}  {name}",key=f"nav_{name}",use_container_width=True,type="primary" if st.session_state.agriscan_page==name else "secondary"):
            st.session_state.agriscan_page=name
            st.rerun()
    st.divider()
    st.markdown("<div class='ag-card'><b style='color:#7FE0B0'>MODEL STATUS</b><p>SVM · RBF kernel</p><small>2 classes · 16 features</small></div>",unsafe_allow_html=True)

pages[st.session_state.agriscan_page][1]()
