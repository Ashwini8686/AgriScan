import streamlit as st
import pandas as pd
from app.components import header,card

def show():
    header("MODEL TRANSPARENCY","Model insights","Architecture, feature engineering and recorded evaluation.")
    a,b,c=st.columns(3)
    a.metric("ALGORITHM","SVM · RBF")
    b.metric("INPUT FEATURES",16)
    c.metric("CLASSES",2)
    card("PIPELINE","StandardScaler → SVC RBF · C=10 · balanced class weights · probability estimates enabled.")
    st.markdown("### Recorded evaluation")
    df=pd.DataFrame({"Metric":["Accuracy","Precision","Recall","F1-score","ROC-AUC"],"Cross-validation (%)":[97.03,94.02,95.43,94.69,99.58],"Holdout (%)":[95.60,90.77,93.65,92.19,98.80]})
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.caption("Previously recorded project metrics. Holdout was image-level, not leaf-, tree- or orchard-level. Final model was retrained on the full dataset.")
    st.markdown("### Feature engineering")
    st.bar_chart(pd.DataFrame({"Feature count":[6,6,4]},index=["RGB statistics","HSV statistics","GLCM texture"]),color="#7FE0B0")
    st.success("The model classifies Healthy and Apple Scab from 16 handcrafted image features.")
    st.warning("It does not detect other diseases, estimate severity, segment lesions or generate Grad-CAM. Evaluation needs independent orchard-level validation.")
