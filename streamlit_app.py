import streamlit as st
from chatbot import SYMPTOMS, analyze_selected_symptoms, reply

st.set_page_config(page_title="MediPredict AI", page_icon="🩺", layout="centered")

# Preserve the original teal/green visual identity from the Flask HTML/CSS.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Nunito Sans','Segoe UI',sans-serif;}
.stApp {
  background: linear-gradient(180deg,#d9efec 0%,#f7fbfb 430px) no-repeat #f7fbfb;
  color:#143635;
}
.block-container {max-width:900px;padding-top:2rem;padding-bottom:3rem;}
.hero {
  background:linear-gradient(120deg,#075e59,#12968b);
  color:#fff;padding:26px 24px;border-radius:16px;text-align:center;
  box-shadow:0 10px 28px rgba(7,94,89,.24);margin-bottom:14px;
}
.hero h1 {color:#fff!important;font-size:2.35rem!important;margin:0!important;font-weight:800;}
.subtitle {text-align:center;color:#48706d;margin:10px 0 4px;font-size:1.04rem;}
.disclaimer {text-align:center;color:#66817e;font-size:.88rem;margin-bottom:22px;}
.section-card {
  background:#fff;border:0;border-top:5px solid #12968b;border-radius:14px;
  padding:20px 22px;margin:22px 0;box-shadow:0 4px 16px rgba(7,94,89,.12);
}
.section-label {
  display:inline-block;background:#075e59;color:white;border-radius:22px;
  padding:5px 15px;font-weight:800;margin-top:-35px;margin-bottom:12px;
}
.report-wrap {background:#fff;border-radius:16px;padding:22px;margin:24px 0;
  box-shadow:0 5px 22px rgba(7,94,89,.12);}
.report-card {border:1px solid #d9ebe8;border-left:5px solid #12968b;
  background:#fbfefe;padding:15px;margin:14px 0;border-radius:10px;}
.condition {background:#f3f9f8;border:1px solid #d9ebe8;padding:12px;
  border-radius:9px;margin:10px 0;}
.score {font-size:.88rem;color:#52716e;}
.notice {background:#fff4df;border:1px solid #edc879;border-radius:10px;
  padding:12px;line-height:1.5;}
.emergency {background:#fff0ef;border:2px solid #bd2922;border-left:7px solid #bd2922;
  border-radius:10px;padding:17px;margin:18px 0;color:#79231e;font-weight:700;}
.stButton>button {
  background:#075e59;color:white;border:0;border-radius:30px;padding:12px 26px;
  font-weight:700;box-shadow:0 6px 18px rgba(7,94,89,.22);
}
.stButton>button:hover {background:#0b7a72;color:white;border:0;}
div[data-baseweb="tag"] {background:#dff2ef!important;color:#075e59!important;}
[data-testid="stChatMessage"] {border:1px solid #d9ebe8;border-radius:12px;background:#fff;}
.stChatInput textarea {background:#fff;}
footer {visibility:hidden;}
</style>
<div class="hero"><h1>⚕ MediPredict AI</h1></div>
<div class="subtitle">AI-Powered Educational Symptom Checker & Health Assistant</div>
<div class="disclaimer">Educational project. This is not a medical diagnosis.</div>
""", unsafe_allow_html=True)

def show_report(response, heading="Your MediPredict AI Analysis"):
    st.markdown(f'<div class="report-wrap"><h2 style="color:#075e59;margin-top:0">{heading}</h2>', unsafe_allow_html=True)
    if response.get("emergency"):
        st.markdown(
            '<div class="emergency">🚨 Emergency warning<br>'
            'These symptoms may require urgent medical attention. Go to the nearest emergency department '
            'or contact local emergency services now. Do not wait for an online assessment.</div>',
            unsafe_allow_html=True
        )
    else:
        if response.get("answer"):
            st.write(response["answer"])
        guidance = response.get("guidance")
        if guidance:
            st.markdown('<div class="report-card"><h3>1. Your symptoms</h3></div>', unsafe_allow_html=True)
            for item in guidance.get("symptom_summary", []):
                st.markdown(f"- {item}")
        if response.get("results"):
            st.markdown('<div class="report-card"><h3>2. Possible conditions (not a diagnosis)</h3></div>', unsafe_allow_html=True)
            for item in response["results"]:
                name = str(item.get("name","")).replace("_"," ").title()
                score = item.get("score","")
                desc = item.get("description","")
                st.markdown(
                    f'<div class="condition"><strong>{name}</strong>'
                    f'<div class="score">Model score: {score}% — not a clinical probability</div>'
                    f'<p>{desc}</p></div>', unsafe_allow_html=True
                )
        if guidance:
            st.markdown('<div class="report-card"><h3>3. Medicine information and safety</h3></div>', unsafe_allow_html=True)
            for item in guidance.get("medicine_guidance", []):
                st.markdown(f"- {item}")
            st.markdown('<div class="report-card"><h3>4. Doctor recommendations</h3></div>', unsafe_allow_html=True)
            for item in guidance.get("doctor_recommendations", []):
                st.markdown(f"- {item}")
        st.markdown(
            '<div class="notice"><strong>Important:</strong> This educational model can be wrong or incomplete. '
            'It cannot prescribe a medicine, dose or timing. Ask a qualified doctor or pharmacist before taking '
            'medicine, and do not delay medical care.</div>', unsafe_allow_html=True
        )
    st.markdown("</div>", unsafe_allow_html=True)

# Main symptom checker
with st.container():
    st.markdown('<div class="section-card"><div class="section-label">Do you have any of these right now?</div>', unsafe_allow_html=True)
    emergency_options = st.multiselect(
        "Emergency warning signs",
        ["Severe difficulty breathing", "Chest pain", "Fainting or unconsciousness"],
        key="emergency_flags",
        label_visibility="collapsed"
    )
    st.markdown("</div>", unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="section-card"><div class="section-label">Select your symptoms</div>', unsafe_allow_html=True)
    selected = st.multiselect(
        "Choose all symptoms that apply",
        options=SYMPTOMS,
        format_func=lambda x: x.replace("_"," ").title(),
        key="main_symptoms",
        label_visibility="collapsed"
    )
    run_analysis = st.button("🔎  Check Symptoms", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

if run_analysis:
    emergency_keys = {"chest_pain", "breathlessness", "coma", "slurred_speech"}
    if emergency_options or emergency_keys.intersection(selected):
        show_report({
            "emergency": True,
            "answer": "A potentially serious warning sign was selected.",
            "results": [],
            "guidance": None
        })
    elif not selected:
        st.warning("Please select at least one symptom before checking.")
    elif len(selected) < 2:
        show_report({
            "emergency": False,
            "answer": "One symptom alone is not enough for a meaningful model-based comparison. Add another symptom if present.",
            "results": [],
            "guidance": {
                "symptom_summary": [s.replace("_"," ").title() for s in selected],
                "medicine_guidance": ["No medicine can be safely selected from one symptom alone. Ask a qualified doctor or pharmacist before taking medication."],
                "doctor_recommendations": ["Record when the symptom started and whether it is worsening. Seek medical advice if it persists or concerns you."]
            }
        })
    else:
        try:
            report = analyze_selected_symptoms(selected)
            show_report(report)
        except Exception as exc:
            st.error("Analysis could not be completed. Please check that model.pkl and dataset files are present. Restart the app after correcting the files.")

st.markdown("---")
st.markdown("## 💬 MediPredict AI Assistant")
st.caption("Ask about symptoms or describe how you are feeling. The assistant provides educational information, not a diagnosis or prescription.")
st.markdown(
    '<div class="notice"><strong>Medical safety:</strong> The assistant cannot prescribe a medicine, dose or schedule. '
    'For chest pain, severe breathing difficulty, fainting or stroke-like symptoms, seek emergency medical care immediately.</div>',
    unsafe_allow_html=True
)

if "medi_chat_history" not in st.session_state:
    st.session_state.medi_chat_history = []

for message in st.session_state.medi_chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("report"):
            show_report(message["report"], heading="Assistant's symptom summary")

prompt = st.chat_input("Describe your symptoms or ask a health question…")
if prompt:
    st.session_state.medi_chat_history.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    response = reply(prompt)
    with st.chat_message("assistant"):
        st.markdown(response.get("answer",""))
        if response.get("emergency"):
            show_report(response, heading="Urgent safety guidance")
        elif response.get("results") or response.get("guidance"):
            show_report(response, heading="Assistant's symptom summary")
    st.session_state.medi_chat_history.append({
        "role":"assistant",
        "content":response.get("answer",""),
        "report": response if (response.get("results") or response.get("guidance") or response.get("emergency")) else None
    })

with st.expander("About this project"):
    st.write("MediPredict AI is a student educational project using a trained machine-learning model and a symptom dataset. Its predictions are not clinically validated and must not be used to make treatment decisions.")
