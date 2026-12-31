from pathlib import Path
import joblib
from flask import Flask, render_template, request
from chatbot import analyze_selected_symptoms, reply

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
_model_data = joblib.load(BASE_DIR / "model.pkl")
SYMPTOMS = list(_model_data["symptoms"])

EMERGENCY = {
    "severe_breathing": "Severe difficulty breathing",
    "chest_pain": "Chest pain",
    "unconscious": "Fainting or unconsciousness",
}
# These signs should bypass the model and show urgent-care guidance.
EMERGENCY_SYMPTOMS = {"chest_pain", "breathlessness", "coma", "slurred_speech"}


@app.route("/", methods=["GET", "POST"])
def home():
    selected = []
    response = None
    message = ""

    if request.method == "POST":
        selected = request.form.getlist("symptoms")
        selected = [s for s in selected if s in SYMPTOMS]
        emergency_checked = bool(request.form.getlist("emergency"))
        emergency_symptom = bool(EMERGENCY_SYMPTOMS.intersection(selected))

        if emergency_checked or emergency_symptom:
            response = {
                "answer": "A potentially serious warning sign was selected. Please seek urgent medical assessment now.",
                "results": [],
                "matched": selected,
                "guidance": None,
                "emergency": True,
            }
        elif not selected:
            message = "Please select at least one symptom before checking."
        elif len(selected) < 2:
            message = "Please select at least 2 symptoms for a more useful educational analysis. Your selected symptom is shown below."
            response = {
                "answer": "One symptom alone is not enough for a meaningful model-based comparison. Add any other symptoms you are experiencing.",
                "results": [],
                "matched": selected,
                "guidance": {
                    "symptom_summary": [s.replace("_", " ").title() for s in selected],
                    "medicine_guidance": ["No medicine can be safely selected from one symptom alone. Ask a qualified doctor or pharmacist before taking medication."],
                    "doctor_recommendations": ["Record when the symptom started and whether it is worsening. Seek medical advice if it persists or concerns you."],
                },
                "emergency": False,
            }
        else:
            try:
                # Use the exact checked symptom values; do not parse them back from free text.
                response = analyze_selected_symptoms(selected)
            except Exception as exc:
                app.logger.exception("Symptom analysis failed")
                message = "Analysis could not be completed. Please check that model.pkl and the dataset files are in the project folder, then restart the app."

    return render_template(
        "index.html",
        symptoms=SYMPTOMS,
        selected=selected,
        message=message,
        warnings=EMERGENCY,
        response=response,
    )


# Keep the standalone chat page available, but the main page now performs the same analysis.
from chatbot import chat_bp
app.register_blueprint(chat_bp)

if __name__ == "__main__":
    app.run(debug=True)
