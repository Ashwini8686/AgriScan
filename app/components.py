import streamlit as st

def apply_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{background:#0B1217;color:#EAF1F3}
    [data-testid="stSidebar"]{background:#111B21;border-right:1px solid #2A3A40}
    [data-testid="stSidebar"] *{color:#DCE8E9}
    [data-testid="stMetric"]{background:#151F25;border:1px solid #2A3A40;padding:16px;border-radius:15px}
    [data-testid="stMetricValue"]{color:#7FE0B0;font-weight:800}
    [data-testid="stMetricLabel"]{color:#AABBC0}
    .ag-hero{background:linear-gradient(120deg,#152B29,#17232C);border:1px solid #34534A;border-radius:20px;padding:25px;margin:5px 0 20px}
    .ag-kicker{color:#7FE0B0;font-size:11px;letter-spacing:2px;font-weight:800}
    .ag-title{font-size:30px;font-weight:800;color:#F2F7F7;margin:6px 0}
    .ag-sub{color:#AFC0C4;font-size:14px}
    .ag-card{background:#151F25;border:1px solid #2A3A40;border-radius:16px;padding:20px;margin:8px 0}
    div.stButton>button,div.stDownloadButton>button{border-radius:10px;background:#1D513D;color:white;border:1px solid #3D765D;font-weight:700}
    div.stButton>button:hover{background:#28694D;color:white;border-color:#7FE0B0}
    [data-testid="stFileUploader"]{background:#151F25;border:1px dashed #56716C;border-radius:15px;padding:12px}
    [data-testid="stTabs"] button[aria-selected="true"]{color:#7FE0B0;border-bottom-color:#7FE0B0}
    hr{border-color:#2A3A40}
    </style>
    """,unsafe_allow_html=True)

def header(kicker,title,subtitle):
    st.markdown(f'<div class="ag-hero"><div class="ag-kicker">{kicker}</div><div class="ag-title">{title}</div><div class="ag-sub">{subtitle}</div></div>',unsafe_allow_html=True)

def card(title,body):
    st.markdown(f'<div class="ag-card"><b>{title}</b><p class="ag-sub">{body}</p></div>',unsafe_allow_html=True)

def probability(label,value):
    st.write(f"**{label} — {value:.1f}%**")
    st.progress(max(0,min(1,float(value)/100)))

def verdict(result,threshold):
    label=result["prediction"]
    score=float(result["healthy_probability"] if label=="Healthy" else result["scab_probability"])
    if score<threshold:
        title,color="UNCERTAIN — RETAKE RECOMMENDED","#F4B886"
    elif label=="Apple Scab":
        title,color="LIKELY APPLE SCAB","#F29CA3"
    else:
        title,color="LIKELY HEALTHY","#7FE0B0"
    st.markdown(f'<div class="ag-card" style="border-left:5px solid {color}"><h2 style="color:{color}">{title}</h2><h1>{score:.1f}%</h1><p class="ag-sub">SVM model probability estimate</p></div>',unsafe_allow_html=True)
    return score
