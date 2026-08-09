import os
import json
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__)

# Reads GEMINI_API_KEY environment variable
client = genai.Client(api_key="AIzaSyYourActualLongKeyStringHere")
patients_db = []

TRIAGE_PROMPT = """
You are an emergency medical triage AI. Evaluate the patient age and symptoms.
Return ONLY a raw JSON object with these keys:
- "urgency": String ("Critical", "Moderate", or "Low")
- "priority_score": Integer from 1 to 10 (10 being immediate life threat)
- "department": Recommended hospital ward (e.g., Cardiology, ER, General Medicine)
- "summary": A concise 1-sentence clinical rationale.

Patient Age: {age}
Symptoms: {symptoms}
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/triage", methods=["POST"])
def evaluate_triage():
    data = request.json
    name = data.get("name")
    age = data.get("age")
    symptoms = data.get("symptoms")

    prompt = TRIAGE_PROMPT.format(age=age, symptoms=symptoms)

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        ai_assessment = json.loads(response.text)
    except Exception as e:
        ai_assessment = {
            "urgency": "Moderate",
            "priority_score": 5,
            "department": "General Assessment",
            "summary": "AI processing error. Manual review required."
        }

    patient_record = {
        "id": len(patients_db) + 1,
        "name": name,
        "age": age,
        "symptoms": symptoms,
        **ai_assessment
    }

    patients_db.append(patient_record)
    patients_db.sort(key=lambda x: x["priority_score"], reverse=True)

    return jsonify({"success": True, "record": patient_record})

@app.route("/api/patients", methods=["GET"])
def get_patients():
    return jsonify(patients_db)

if __name__ == "__main__":
    app.run(debug=True, port=5000)