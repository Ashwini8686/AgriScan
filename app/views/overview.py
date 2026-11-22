import streamlit as st
import pandas as pd
from src.database import get_prediction_history
from app.components import header,card

def show():
    header("APPLE LEAF DISEASE INTELLIGENCE","Orchard overview","Your workspace for image-based Apple Scab screening and monitoring.")
    try:
        df=get_prediction_history(500)
    except Exception as e:
        st.error(str(e)); df=pd.DataFrame()
    total=len(df)
    scab=int((df.prediction=="Apple Scab").sum()) if total else 0
    healthy=int((df.prediction=="Healthy").sum()) if total else 0
    rate=100*scab/total if total else 0
    a,b,c,d=st.columns(4)
    a.metric("TOTAL SCANS",total)
    b.metric("APPLE SCAB",scab)
    c.metric("HEALTHY",healthy)
    d.metric("SCAB RATE",f"{rate:.1f}%")
    left,right=st.columns([1.3,1])
    with left:
        card("START A NEW ANALYSIS","Upload an apple leaf photograph and inspect its model classification.")
        if st.button("＋ OPEN DISEASE DIAGNOSIS",type="primary",use_container_width=True):
            st.session_state.agriscan_page="Disease Diagnosis"; st.rerun()
    with right:
        card("MODEL SNAPSHOT","StandardScaler + SVM RBF · C=10 · balanced weights · probability estimates enabled.")
        card("SUPPORTED CLASSES","Healthy (0) and Apple Scab (1). Binary classification only.")
    st.markdown("### Scan activity")
    if total:
        chart=df.copy()
        chart["created_at"]=pd.to_datetime(chart.created_at,errors="coerce")
        daily=chart.dropna(subset=["created_at"]).groupby(chart.created_at.dt.date).size()
        if not daily.empty: st.area_chart(daily,color="#7FE0B0")
        st.dataframe(df.head(8),use_container_width=True,hide_index=True)
    else:
        card("NO SCANS RECORDED","Your recent diagnosis records will appear here.")
    st.caption("Screening support only. Model predictions are not definitive agricultural diagnoses.")
