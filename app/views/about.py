import streamlit as st
from app.components import header,card

def show():
    header("PROJECT INFORMATION","About AgriScan","A machine-learning academic prototype for apple leaf screening.")
    card("PROJECT OVERVIEW","AgriScan classifies apple leaf images into Healthy and Apple Scab using handcrafted colour and texture features with an SVM.")
    st.markdown("### Problem statement")
    st.write("Visual inspection can be time-consuming. This project explores image features and supervised learning for preliminary apple leaf screening.")
    st.markdown("### Dataset")
    st.dataframe({"Class":["Healthy","Apple Scab","Total"],"Images":[1645,630,2275]},hide_index=True,use_container_width=True)
    st.caption("Selected PlantVillage subset · 256 × 256 pixel images.")
    st.markdown("### Processing")
    st.write("RGB statistics (6) · HSV statistics (6) · GLCM texture properties (4).")
    st.markdown("### Technology")
    st.write("Python · Streamlit · NumPy · Pandas · Pillow · scikit-image · scikit-learn · SQLite · Joblib")
    st.warning("AgriScan is an educational screening prototype, not a definitive diagnosis. Confirm suspected disease with an agricultural expert before treatment.")
    st.markdown("### Current scope")
    st.write("Binary apple leaf classification only. No validated severity estimation, weather forecasting, lesion segmentation or fungicide recommendations.")
