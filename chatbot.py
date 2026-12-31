import re
from pathlib import Path
import joblib
import pandas as pd
from flask import Blueprint, render_template, request

chat_bp = Blueprint("chat", __name__)

# Resolve project assets relative to this file, not the process working directory.
# Streamlit Cloud may start the app from a different working directory.
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"
DESCRIPTION_PATHS = [
    BASE_DIR / "dataset" / "symptom_Description.csv",
    BASE_DIR / "symptom_Description.csv",
]

# Reuse the trained model used by the symptom checker.
if not MODEL_PATH.is_file():
    raise FileNotFoundError(f"Required model file not found: {MODEL_PATH}")
_model_data = joblib.load(MODEL_PATH)
MODEL = _model_data["model"]
ENCODER = _model_data["encoder"]
SYMPTOMS = _model_data["symptoms"]

_description_path = next((p for p in DESCRIPTION_PATHS if p.is_file()), None)
if _description_path is None:
    raise FileNotFoundError(
        "Could not find symptom_Description.csv. Expected it in "
        f"'{BASE_DIR / 'dataset'}' or '{BASE_DIR}'."
    )
_desc_df = pd.read_csv(_description_path)
INFO = {str(d).strip(): str(t) for d, t in zip(_desc_df["Disease"], _desc_df["Description"])}

ALIASES = {
    "fever": ["fever", "high temperature", "temperature", "bukhar"],
    "mild_fever": ["mild fever", "slight fever"],
    "headache": ["headache", "head pain", "sar dard", "sir dard"],
    "back_pain": ["back pain", "lower back pain", "kamar dard"],
    "chest_pain": ["chest pain", "pain in chest", "seene mein dard", "seena dard"],
    "breathlessness": ["shortness of breath", "difficulty breathing", "breathless", "saans nahi aa rahi", "saans lene mein mushkil"],
    "cough": ["cough", "khansi"],
    "vomiting": ["vomiting", "throwing up", "ulti"],
    "nausea": ["nausea", "feeling sick"],
    "diarrhoea": ["diarrhea", "diarrhoea", "loose motions", "loose motion"],
    "abdominal_pain": ["abdominal pain", "stomach pain", "stomach ache", "pet dard", "pait dard"],
    "joint_pain": ["joint pain", "joints hurt"],
    "fatigue": ["fatigue", "tiredness", "very tired", "thakan", "weakness"],
    "itching": ["itching", "itchy", "khujli"],
    "skin_rash": ["skin rash", "rash", "red rash"],
    "dizziness": ["dizziness", "dizzy", "chakkar"],
    "burning_micturition": ["burning urination", "burning while urinating", "painful urination"],
    "yellowish_skin": ["yellow skin", "yellowish skin"],
    "yellowing_of_eyes": ["yellow eyes", "yellowing of eyes"],
    "blurred_and_distorted_vision": ["blurred vision", "blurry vision"],
    "weakness_in_limbs": ["weakness in arms or legs", "weak limbs"],
    "slurred_speech": ["slurred speech", "speech is unclear"],
    "coma": ["unconscious", "unconsciousness", "coma"],
}

EMERGENCY_TERMS = [
    "chest pain", "severe difficulty breathing", "difficulty breathing",
    "shortness of breath", "can't breathe", "cannot breathe", "unconscious",
    "fainting", "fainted", "seizure", "slurred speech", "one side weakness",
    "severe bleeding", "suicidal", "khudkushi", "behosh", "saans nahi aa rahi",
    "seene mein dard", "stroke"
]
MEDICINE_TERMS = [
    "medicine", "medication", "tablet", "pill", "drug", "dose", "dosage",
    "dawai", "dawa", "goli", "what should i take", "which medicine"
]


def _normalise(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def extract_symptoms(question):
    q = _normalise(question)
    found = set()
    for symptom in SYMPTOMS:
        phrase = _normalise(symptom.replace("_", " "))
        if phrase and re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", q):
            found.add(symptom)
    for canonical, phrases in ALIASES.items():
        for phrase in phrases:
            p = _normalise(phrase)
            if p and re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", q):
                if canonical in SYMPTOMS:
                    found.add(canonical)
                break
    if "fever" in q.split() and "high_fever" in SYMPTOMS:
        found.add("high_fever")
    return sorted(found)


def _structured_guidance(matched):
    """Conservative, non-prescriptive guidance for the educational demo."""
    readable = [s.replace("_", " ").title() for s in matched]
    emergency_matched = {"chest_pain", "breathlessness", "coma", "slurred_speech"} & set(matched)
    doctor_items = [
        "Arrange an assessment with a qualified doctor, especially if symptoms are new, persistent or getting worse.",
        "Tell the clinician when the symptoms started, how severe they are, your temperature (if measured), allergies and any medicines you already use.",
        "Rest and drink fluids if you can do so safely; monitor symptoms and avoid self-starting antibiotics."
    ]
    if emergency_matched:
        doctor_items.insert(0, "A potentially urgent symptom was recognised. Seek emergency medical care now rather than relying on this chatbot.")
    return {
        "symptom_summary": readable,
        "medicine_guidance": [
            "This chatbot cannot safely select a medicine, dose or schedule from symptoms alone.",
            "A doctor or pharmacist should check the likely cause, age, allergies, pregnancy status, medical history and other medicines before recommending treatment.",
            "Do not start antibiotics or combine medicines without professional advice. Follow the product label and clinician's instructions for any medicine that is approved for you."
        ],
        "doctor_recommendations": doctor_items,
    }


def analyze_selected_symptoms(selected):
    """Return a structured educational report for checkbox-selected model features."""
    matched = sorted({s for s in selected if s in SYMPTOMS})
    if len(matched) < 2:
        raise ValueError("At least two recognised symptoms are required for model predictions.")

    row = pd.DataFrame([[int(s in matched) for s in SYMPTOMS]], columns=SYMPTOMS)
    probabilities = MODEL.predict_proba(row)[0]
    top_indices = probabilities.argsort()[::-1][:3]
    results = []
    for idx in top_indices:
        disease = str(ENCODER.classes_[idx])
        results.append({
            "name": disease,
            "score": round(float(probabilities[idx]) * 100, 1),
            "description": INFO.get(disease, "No description is available in the project dataset."),
        })

    return {
        "answer": "The symptoms below were recognised. These are model-generated possibilities from the project's dataset, not a diagnosis. Model scores are not your real-world chance of having a disease.",
        "results": results,
        "matched": matched,
        "guidance": _structured_guidance(matched),
        "emergency": False,
    }


def reply(question):
    q = question.strip()
    q_norm = _normalise(q)

    if any(_normalise(term) in q_norm for term in EMERGENCY_TERMS):
        return {
            "answer": ("Your message includes a potentially serious warning sign. Please seek emergency medical help now or go to the nearest hospital. Do not wait for an online chatbot assessment."),
            "results": [], "matched": [], "guidance": None, "emergency": True
        }

    matched = extract_symptoms(q)
    if len(matched) >= 2:
        return analyze_selected_symptoms(matched)

    if any(_normalise(term) in q_norm for term in MEDICINE_TERMS):
        return {
            "answer": ("I can explain general medicine information, but I cannot choose a medicine or provide a dose or timing for you. The safe option depends on the cause, age, allergies, pregnancy status, other medicines and medical history. Please speak with a qualified doctor or pharmacist. Describe your symptoms and I can show educational possibilities."),
            "results": [], "matched": [], "guidance": None, "emergency": False
        }

    if len(matched) == 1:
        return {
            "answer": ("I recognised one symptom: " + matched[0].replace("_", " ") +
                       ". Please add another symptom if present, and mention how long you have had it and whether it is getting worse. This tool cannot diagnose a disease."),
            "results": [], "matched": matched, "guidance": None, "emergency": False
        }

    for name, description in INFO.items():
        short = re.sub(r"\(.*?\)", "", name).strip().lower()
        if short and short in q.lower():
            return {"answer": f"{name}: {description} This is general educational information, not a diagnosis.",
                    "results": [], "matched": [], "guidance": None, "emergency": False}

    return {
        "answer": ("Please describe at least two symptoms in everyday words, for example: 'I have headache, cough and fever'. Also mention how long they have lasted and whether they are getting worse. If you have chest pain, severe breathing difficulty, fainting or stroke-like symptoms, seek emergency help immediately."),
        "results": [], "matched": [], "guidance": None, "emergency": False
    }


@chat_bp.route("/chat", methods=["GET", "POST"])
def chat():
    question = request.form.get("question", "").strip()
    response = reply(question) if question else None
    return render_template("chat.html", question=question, response=response)
