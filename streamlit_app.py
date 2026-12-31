from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from chatbot import SYMPTOMS, analyze_selected_symptoms, reply

st.set_page_config(
    page_title="MediPredict AI | Clinical Intelligence",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Dark clinical dashboard theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root {
  --bg:#0b1422; --panel:#152337; --panel2:#192b41; --line:#2a4058;
  --muted:#91a5bb; --text:#e8f1fb; --cyan:#56d9e8; --teal:#3dd6b0;
  --blue:#5d9df7; --red:#ff737d; --amber:#f4c56a;
}
html,body,[class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:var(--bg);color:var(--text);}
[data-testid="stHeader"] {background:rgba(11,20,34,.92);}
.block-container {max-width:1600px;padding:1.15rem 2rem 3rem;}
[data-testid="stSidebar"] {background:#111e30;border-right:1px solid #26394f;}
[data-testid="stSidebar"] > div {padding-top:1.2rem;}
[data-testid="stSidebar"] * {color:#d8e5f3;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#9eb1c5;}
.sidebar-brand {font-family:'Space Grotesk';font-weight:700;font-size:1.25rem;color:#f0f7ff;padding:8px 4px 4px;}
.sidebar-sub {font-size:.62rem;letter-spacing:1.3px;color:#7791a9;margin:0 4px 22px;}
.side-status {background:#1a3042;border:1px solid #2d5263;border-radius:10px;padding:12px;margin-top:20px;color:#9fb7ca;font-size:.78rem;}
.topbar {display:flex;align-items:center;justify-content:space-between;gap:14px;
  background:#111f31;border:1px solid #26394f;border-radius:13px;padding:13px 18px;margin-bottom:18px;}
.topbrand {font-family:'Space Grotesk';font-size:1.15rem;font-weight:700;color:#f1f7ff;}
.topmeta {font-size:.78rem;color:#9db1c6;text-align:right;}
.pill {display:inline-block;border:1px solid #28665f;background:#153b3b;color:#64e4c1;
  padding:5px 10px;border-radius:20px;font-size:.7rem;font-weight:700;margin-right:6px;}
.pill-blue {border-color:#365477;background:#1b3049;color:#91c1ff;}
.page-head {background:#152337;border:1px solid #2a4058;border-radius:13px;padding:18px 20px;margin-bottom:16px;}
.page-head h2 {font-family:'Space Grotesk';font-size:1.3rem;color:#eff6ff;margin:0 0 4px;}
.page-head p {color:#91a5bb;font-size:.83rem;margin:0;}
.panel {background:#152337;border:1px solid #2a4058;border-radius:13px;padding:16px 17px;margin-bottom:15px;}
.panel-title {font-size:.76rem;font-weight:800;letter-spacing:.35px;text-transform:uppercase;color:#d8e6f4;margin-bottom:13px;}
.panel-sub {font-size:.75rem;color:#91a5bb;}
.stat-card {background:linear-gradient(145deg,#182b40,#142235);border:1px solid #2a4058;border-radius:12px;padding:15px;min-height:105px;}
.stat-label {font-size:.73rem;color:#9bb0c4;margin-bottom:8px;}
.stat-value {font-family:'Space Grotesk';font-size:1.65rem;color:#f2f7fc;font-weight:700;}
.stat-foot {font-size:.68rem;color:#6f8ba5;margin-top:4px;}
.visual-stage {min-height:290px;display:flex;flex-direction:column;justify-content:center;align-items:center;
  border:1px solid #29445b;border-radius:11px;
  background:radial-gradient(ellipse at 50% 50%,rgba(28,101,126,.24),transparent 55%),
  linear-gradient(rgba(73,117,148,.07) 1px,transparent 1px),
  linear-gradient(90deg,rgba(73,117,148,.07) 1px,transparent 1px),#101e30;
  background-size:auto,24px 24px,24px 24px,auto;text-align:center;padding:18px;}
.visual-icon {font-size:4.2rem;filter:drop-shadow(0 0 20px rgba(86,217,232,.35));}
.visual-title {font-family:'Space Grotesk';font-size:1.15rem;color:#dffaff;font-weight:700;margin-top:8px;}
.visual-copy {max-width:480px;color:#91a9bd;font-size:.78rem;margin-top:5px;}
.trace {width:90%;height:44px;margin-top:20px;}
.trace svg {width:100%;height:100%;}
.mini-card {background:#192b41;border:1px solid #2a4058;border-radius:10px;padding:13px;}
.mini-label {font-size:.7rem;color:#9eb2c6;}
.mini-value {font-family:'Space Grotesk';font-size:1.25rem;font-weight:700;color:#eff7ff;margin-top:4px;}
.progress-track {height:7px;background:#263a50;border-radius:8px;overflow:hidden;margin:8px 0 5px;}
.progress-fill {height:100%;border-radius:8px;background:linear-gradient(90deg,#4c9bf2,#43d8b6);}
.result-card {background:#192b41;border:1px solid #2c465f;border-left:4px solid #50d7d2;border-radius:10px;padding:14px;margin:10px 0;}
.result-name {font-family:'Space Grotesk';font-size:1rem;font-weight:700;color:#e8f6ff;}
.result-desc {font-size:.78rem;color:#a7bbce;margin-top:7px;line-height:1.5;}
.score-label {font-size:.7rem;color:#8fa8bf;margin-top:5px;}
.safe-note {background:#352d22;border:1px solid #79613a;color:#f2d8a5;border-radius:10px;padding:12px;font-size:.78rem;line-height:1.5;}
.emergency-note {background:#3a2029;border:1px solid #91404b;color:#ffd5d8;border-radius:10px;padding:14px;font-weight:700;}
.stButton>button {background:linear-gradient(100deg,#147b83,#1a9a8b);color:#f5ffff;border:1px solid #3bb9b1;
  border-radius:9px;font-weight:700;min-height:42px;}
.stButton>button:hover {background:linear-gradient(100deg,#1a929b,#20aa98);color:white;border:1px solid #6ce4d7;}
.stTextInput input,.stTextArea textarea,[data-baseweb="select"]>div {
  background:#101e30!important;color:#e6f0fa!important;border:1px solid #34516b!important;border-radius:8px!important;
}
.stMultiSelect [data-baseweb="tag"] {background:#1a4b54!important;color:#b9f6ee!important;}
label,p,span {color:inherit;}
[data-testid="stChatMessage"] {background:#17283d;border:1px solid #2b425b;border-radius:11px;}
[data-testid="stChatInput"] textarea {background:#101e30!important;color:#eff7ff!important;}
hr {border-color:#26394f;}
footer {visibility:hidden;}
small {color:#91a5bb;}
@media(max-width:900px) {.block-container{padding:1rem;} .topmeta{display:none;}}
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar navigation ----------
with st.sidebar:
    st.markdown('<div class="sidebar-brand">✚ MediPredict AI</div><div class="sidebar-sub">PREDICTIVE HEALTH PLATFORM</div>', unsafe_allow_html=True)
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Symptom Assessment", "AI Assistant", "Model Information"],
        label_visibility="visible",
        key="navigation",
    )
    st.markdown("---")
    st.markdown(
        '<div class="side-status">🟢 <b>Application status: Ready</b><br>'
        '<span style="color:#87a1b8">Educational model loaded locally</span></div>',
        unsafe_allow_html=True
    )
    st.caption("MediPredict AI · Student project")

# ---------- Top bar ----------
st.markdown("""
<div class="topbar">
  <div class="topbrand">✚ &nbsp;MediPredict AI</div>
  <div class="topmeta"><span class="pill">● MODEL READY</span>
  <span class="pill pill-blue">ML SYMPTOM MODEL</span><br>
  Educational decision-support interface</div>
</div>
""", unsafe_allow_html=True)

def page_header(title, subtitle):
    st.markdown(f'<div class="page-head"><h2>{title}</h2><p>{subtitle}</p></div>', unsafe_allow_html=True)

def stat(label, value, foot):
    st.markdown(f'<div class="stat-card"><div class="stat-label">{label}</div><div class="stat-value">{value}</div><div class="stat-foot">{foot}</div></div>', unsafe_allow_html=True)

def report_panel(report):
    st.markdown('<div class="panel"><div class="panel-title">AI symptom assessment results</div>', unsafe_allow_html=True)
    if report.get("emergency"):
        st.markdown('<div class="emergency-note">🚨 Potential emergency warning sign. Seek emergency medical care now. Do not rely on this app for emergency assessment.</div>', unsafe_allow_html=True)
    else:
        if report.get("answer"):
            st.markdown(f'<p class="panel-sub">{report["answer"]}</p>', unsafe_allow_html=True)
        guidance = report.get("guidance") or {}
        if guidance.get("symptom_summary"):
            st.markdown("**Symptoms recognised**")
            st.write(", ".join(guidance["symptom_summary"]))
        if report.get("results"):
            st.markdown("**Possible conditions from the trained model**")
            for item in report["results"]:
                name = str(item.get("name","")).replace("_"," ").title()
                score = float(item.get("score",0) or 0)
                desc = item.get("description","")
                pct = max(0,min(100,score))
                st.markdown(
                    f'<div class="result-card"><div class="result-name">{name}</div>'
                    f'<div class="score-label">Model score: {score:.1f}% · not a clinical probability</div>'
                    f'<div class="progress-track"><div class="progress-fill" style="width:{pct}%"></div></div>'
                    f'<div class="result-desc">{desc}</div></div>',
                    unsafe_allow_html=True
                )
        if guidance:
            st.markdown("**Medicine information & safety**")
            for item in guidance.get("medicine_guidance", []):
                st.markdown(f"- {item}")
            st.markdown("**Doctor recommendations**")
            for item in guidance.get("doctor_recommendations", []):
                st.markdown(f"- {item}")
        st.markdown('<div class="safe-note"><b>Medical safety:</b> Educational information only. This model cannot prescribe a medicine, dose or timing. Consult a qualified doctor or pharmacist before taking medication.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

def run_assessment(key_prefix="dash"):
    st.markdown('<div class="panel"><div class="panel-title">Symptom input & assessment</div>', unsafe_allow_html=True)
    emergency = st.multiselect(
        "Current emergency warning signs",
        ["Severe difficulty breathing", "Chest pain", "Fainting or unconsciousness"],
        key=f"{key_prefix}_emergency"
    )
    selected = st.multiselect(
        "Select symptoms",
        options=SYMPTOMS,
        format_func=lambda x: x.replace("_"," ").title(),
        key=f"{key_prefix}_symptoms",
        placeholder="Search and select symptoms…"
    )
    if st.button("Run AI symptom assessment", key=f"{key_prefix}_run", use_container_width=True):
        urgent = bool(emergency) or bool({"chest_pain","breathlessness","coma","slurred_speech"}.intersection(selected))
        if urgent:
            st.session_state["last_assessment"] = {"emergency":True,"results":[],"guidance":None,"answer":"Potentially serious warning sign selected."}
        elif len(selected) < 2:
            st.warning("Select at least two symptoms for a model comparison. One symptom alone is not enough to provide a useful model output.")
        else:
            try:
                st.session_state["last_assessment"] = analyze_selected_symptoms(selected)
            except Exception:
                st.error("The model could not complete the assessment. Check that model.pkl and dataset files are present.")
    st.markdown("</div>", unsafe_allow_html=True)
    if st.session_state.get("last_assessment"):
        report_panel(st.session_state["last_assessment"])

def assistant():
    st.markdown('<div class="panel"><div class="panel-title">Conversational health assistant</div><p class="panel-sub">Describe symptoms or ask a general health question. This assistant provides educational information only.</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="safe-note">For chest pain, severe breathing difficulty, fainting or stroke-like symptoms, seek emergency medical care immediately.</div>', unsafe_allow_html=True)
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("report"):
                report_panel(msg["report"])
    prompt = st.chat_input("Describe your symptoms or ask a health question…")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        response = reply(prompt)
        answer = response.get("answer") or "Here is an educational summary based on the recognised symptoms."
        with st.chat_message("assistant"):
            st.markdown(answer)
            if response.get("emergency") or response.get("results") or response.get("guidance"):
                report_panel(response)
        st.session_state.chat_history.append({
            "role":"assistant","content":answer,
            "report":response if (response.get("emergency") or response.get("results") or response.get("guidance")) else None
        })

if page == "Dashboard":
    page_header("Clinical Intelligence Dashboard", "Symptom-based educational assessment · Model-powered insights")
    # Actual project metrics, not fabricated patient measurements.
    c1,c2,c3,c4 = st.columns(4)
    with c1: stat("AVAILABLE SYMPTOM FEATURES", f"{len(SYMPTOMS)}", "Features in the trained model")
    with c2: stat("ASSESSMENT ENGINE", "ONLINE", "Local model loaded")
    with c3: stat("CHAT ASSISTANT", "READY", "Symptom-aware conversation")
    with c4: stat("CLINICAL STATUS", "EDUCATIONAL", "Not validated for clinical use")
    left,right = st.columns([2.05,1], gap="medium")
    with left:
        st.markdown("""
        <div class="panel">
          <div class="panel-title">AI DIAGNOSTIC WORKSPACE · SYMPTOM INTELLIGENCE</div>
          <div class="visual-stage">
            <div class="visual-icon">🫀</div>
            <div class="visual-title">MediPredict Symptom Intelligence</div>
            <div class="visual-copy">A machine-learning interface that maps selected symptoms to possible conditions using the project's trained dataset.</div>
            <div class="trace"><svg viewBox="0 0 600 55" preserveAspectRatio="none"><path d="M0 29 L90 29 L110 27 L125 29 L145 29 L165 6 L182 49 L202 18 L220 29 L300 29 L320 27 L340 29 L360 29 L380 12 L395 42 L412 23 L430 29 L600 29" fill="none" stroke="#56d9e8" stroke-width="2.2"/><path d="M0 29 L600 29" stroke="#34546b" stroke-width="1" stroke-dasharray="4 8"/></svg></div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('<div class="panel"><div class="panel-title">Start a new assessment</div><p class="panel-sub">Select the symptoms currently experienced. Your model output will appear below this form.</p></div>', unsafe_allow_html=True)
        run_assessment("dashboard")
    with right:
        st.markdown("""
        <div class="panel">
          <div class="panel-title">SYSTEM & SAFETY MONITOR</div>
          <div class="mini-card"><div class="mini-label">Model integration</div><div class="mini-value" style="color:#50d9b7">Connected</div><div class="panel-sub">Trained project model</div></div><br>
          <div class="mini-card"><div class="mini-label">Symptom feature space</div><div class="mini-value">Dataset-based</div><div class="panel-sub">Uses existing symptom columns</div></div><br>
          <div class="safe-note"><b>Emergency guidance</b><br>Chest pain, severe breathing difficulty, fainting or stroke-like symptoms need urgent medical assessment.</div>
        </div>
        <div class="panel">
          <div class="panel-title">HOW TO USE</div>
          <p class="panel-sub">1. Select at least two symptoms.</p>
          <p class="panel-sub">2. Run the AI assessment.</p>
          <p class="panel-sub">3. Review possible conditions and descriptions.</p>
          <p class="panel-sub">4. Discuss any health concern with a qualified clinician.</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 💬 AI Health Assistant")
    assistant()

elif page == "Symptom Assessment":
    page_header("Symptom Assessment", "Select symptoms to receive an educational model-based report.")
    run_assessment("assessment")

elif page == "AI Assistant":
    page_header("MediPredict AI Assistant", "Conversational symptom guidance and health education.")
    assistant()

else:
    page_header("Model Information", "About the project model and responsible use.")
    st.markdown("""
    <div class="panel">
      <div class="panel-title">MODEL OVERVIEW</div>
      <p class="panel-sub">MediPredict AI is a student educational project. It uses a trained machine-learning model and a symptom dataset to produce possible-condition predictions.</p>
      <p class="panel-sub">The model's scores are dataset/model outputs, not calibrated clinical probabilities. The system is not a medical device and has not been clinically validated.</p>
    </div>
    <div class="panel">
      <div class="panel-title">RESPONSIBLE USE</div>
      <p class="panel-sub">Do not use this app to diagnose disease, select prescription medicines, calculate doses, or delay medical care. A qualified healthcare professional must assess symptoms and treatment options.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"**Symptom features loaded:** {len(SYMPTOMS)}")
