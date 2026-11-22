import streamlit as st
from src.database import get_prediction_history,clear_prediction_history
from app.components import header

def show():
    header("ORCHARD RECORDS","Scan history","Review, filter and export saved image classifications.")
    try: df=get_prediction_history(500)
    except Exception as e: st.error(str(e)); return
    if df.empty:
        st.info("No scans recorded yet. Complete a diagnosis first."); return
    a,b,c=st.columns(3)
    a.metric("TOTAL RECORDS",len(df))
    b.metric("APPLE SCAB",int((df.prediction=="Apple Scab").sum()))
    c.metric("HEALTHY",int((df.prediction=="Healthy").sum()))
    q=st.text_input("Search filename")
    choice=st.selectbox("Classification",["All","Healthy","Apple Scab"])
    view=df.copy()
    if q: view=view[view.filename.str.contains(q,case=False,na=False)]
    if choice!="All": view=view[view.prediction==choice]
    st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("EXPORT CSV",view.to_csv(index=False).encode(),"agriscan_history.csv","text/csv")
    with st.expander("Clear local scan history"):
        st.warning("This permanently deletes all local scan records.")
        if st.checkbox("I understand",key="confirm_clear"):
            if st.button("DELETE ALL HISTORY"):
                clear_prediction_history(); st.rerun()
