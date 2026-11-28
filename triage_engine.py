import os #Bring the OS toolbox. We use it to fetch our secret Google API key safely. It works on windows, mac linux etc
from typing import Literal # Bring the rule-maker. It forces urgency to be only "High","MEDIUM"or "LOW". No other words allowed
from pydantic import BaseModel, Field # BaseModel=the empty form, field= the description on each box of the form, it's forces Gemini AI to answer in a clean format, not stories
from google import genai # Bring the Google AI toolbox. This lets our code talk to Gemini AI.
from google.genai import types # Brings the settings for Gemini "Answer using this exact form (pydantic)

# 1. Deterministic Red-Flag Safety Override (English, Swahili & Sheng)
RED_FLAG_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "shortness of breath", "unconscious", "fainted", "convulsions", "seizure",
    "heavy bleeding", "vomiting blood", "coughing blood", "severe headache",
    "stiff neck", "suicidal", "kill myself", "stroke", "paralysis",
    # Swahili & Sheng red flags
    "kifua kinauma sana", "nashindwa kupumua", "kupumua kwa shida",
    "amezimia", "degedege", "kutoka damu nyingi", "kutapika damu",
    "shingo ngumu", "kuchanganyikiwa"
]

KENYA_EMERGENCY_RESPONSE = {
    "urgency": "HIGH",
    "urgency_label": "EMERGENCY - Go to Hospital Immediately",
    "possible_causes": ["Critical medical warning signs detected requiring urgent clinical evaluation"],
    "first_aid_tips": [
        "Call Kenya Emergency Services immediately: 999, 112, or Kenya Red Cross at 1199.",
        "Go to the nearest Level 4/5 hospital or emergency department right away.",
        "Do not drive yourself if feeling dizzy, weak, or breathless; ask someone to accompany you.",
        "Keep the person calm, seated upright (if breathless), or in the recovery position (if drowsy)."
    ],
    "red_flags_checked": "CRITICAL DANGER SIGNS DETECTED in symptom description.",
    "clinician_handoff": "URGENT TRIAGE ALERT: Patient reported high-risk emergency symptoms requiring immediate stabilization and physician assessment.",
    "disclaimer": "AfyaBot provides educational triage guidance only and is NOT a medical diagnosis."
}

# BACKUP DICTIONARY - if AI returns empty, use this so it never shows blank
FALLBACK_CAUSES = {
    "fever": ["Common cold / flu", "Malaria", "Infection"],
    "heartburn": ["Acid reflux (GERD)", "Spicy / late food", "Stomach ulcers"],
    "headache": ["Dehydration", "Stress / lack of sleep", "Migraine"],
    "stomach": ["Food poisoning", "Gas / indigestion", "Stomach infection"],
    "cough": ["Common cold", "Allergies", "Chest infection"],
}

FALLBACK_TIPS = [
    "Drink clean water and rest.",
    "Avoid spicy, oily and late-night food.",
    "If symptoms worsen, go to nearest clinic within 24 hours."
]

# 2. Structured Schema for AI Triage Output
class TriageAssessment(BaseModel):
    urgency: Literal["LOW", "MEDIUM", "HIGH"] = Field(
        description="LOW = Self-care at home; MEDIUM = Visit local dispensary/clinic within 24h; HIGH = Urgent hospital care now."
    )
    urgency_label: str = Field(
        description="Short action headline, e.g., 'Medium - Visit a Clinic Within 24 Hours'"
    )
    possible_causes: list[str] = Field(
        description="Up to 3 possible common conditions relevant to Kenya (e.g., Malaria, Typhoid, Upper Respiratory Infection, Gastroenteritis)."
    )
    first_aid_tips: list[str] = Field(
        description="3 to 4 safe, practical first-aid and home-care tips (hydration, rest, ORS, fever sponging). Never prescribe prescription drugs or antibiotic dosages."
    )
    red_flags_checked: str = Field(
        description="Specific danger signs the patient should watch out for that would escalate this to an emergency."
    )
    clinician_handoff: str = Field(
        description="A concise 2-3 sentence clinical summary in English that the patient can show a nurse or doctor at a Kenyan clinic."
    )
    disclaimer: str = Field(
        default="This is for educational guidance only, not a medical doctor's diagnosis."
    )

SYSTEM_INSTRUCTION = """
You are AfyaBot, a safe, empathetic digital health triage assistant built for Kenya.
- Users may write in English, Swahili, or Sheng (Kenyan slang). Respond in the same primary language the user used, EXCEPT keep 'clinician_handoff' in clear English for medical staff.
- Ground your reasoning in Kenyan primary healthcare context (common conditions like Malaria, Typhoid, Cholera, pneumonia, gastritis, viral URI) and Kenya Ministry of Health / WHO primary care practices.
- NEVER claim to diagnose a disease definitively. Use phrases like 'Possible causes to discuss with a clinician include...'.
- NEVER prescribe antibiotics, antimalarials, or specific drug dosages. Only suggest safe supportive care (e.g., clean water, Oral Rehydration Salts (ORS), rest, tepid sponging).
- If symptoms suggest severe malaria, meningitis, pneumonia in a child, pregnancy bleeding, or severe dehydration, set urgency to HIGH and advise immediate hospital care (999 / 112 / 1199).
"""

def _load_api_key(api_key: str | None = None) -> str:
    if api_key:
        return api_key #uses key passed in directly
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"] #or use environment variable
    secrets_path = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml") #build file path
    if os.path.exists(secrets_path): #checks file exists before opening
        with open(secrets_path, "r", encoding="utf-8") as f: #open the file
            for line in f: #read line by line
                line = line.strip() #remove surrounding whitespace
                if line.startswith("GEMINI_API_KEY"): #find the API key line
                    _, val = line.split("=", 1) #split on first '='
                    return val.strip().strip('"').strip("'") #strip quotes, return key
    raise ValueError("Missing GEMINI_API_KEY. Add it to .streamlit/secrets.toml or set the environment variable.") #error if not found anywhere

def check_red_flags(symptoms: str) -> bool:
    text = symptoms.lower()
    return any(flag in text for flag in RED_FLAG_KEYWORDS)

def run_triage(symptoms: str, api_key: str | None = None) -> dict:
    # Step A: Deterministic safety check first
    if check_red_flags(symptoms):
        return KENYA_EMERGENCY_RESPONSE

    # Step B: Call Gemini API for structured clinical triage
    try:
        #Step B: Call Gemini API
        key = _load_api_key(api_key)
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Patient symptoms: {symptoms}",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=TriageAssessment,
                temperature=0.2,
            ),
        )

        result = TriageAssessment.model_validate_json(response.text)
        data = result.model_dump()

        # If AI gave empty causes, fill from backup
        if not data.get("possible_causes"):
            text = symptoms.lower()
            for key, causes in FALLBACK_CAUSES.items():
                if key in text:
                    data["possible_causes"] = causes
                    break
            if not data.get("possible_causes"):
                data["possible_causes"] = ["General infection / illness - needs check-up"]

        if not data.get("first_aid_tips"):
            data["first_aid_tips"] = FALLBACK_TIPS

        return data

    except Exception as e:
        print(f"Gemini failed: {e}")
        return {
            "urgency": "MEDIUM",
            "urgency_label": "Medium - Visit a Clinic Within 24 Hours",
            "possible_causes": ["General infection / illness - needs check-up"],
            "first_aid_tips": FALLBACK_TIPS,
            "red_flags_checked": "If you have chest pain, difficulty breathing, or heavy bleeding, call 999 now.",
            "clinician_handoff": "AI offline. Patient reported: " + symptoms,
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }

# Quick Day 1 Terminal Test
if __name__ == "__main__":
    test_cases = [
        "Niko na homa kali, kichwa kinauma na mwili unatetemeka tangu jana",
        "I have severe chest pain and difficulty breathing",
        "Mild runny nose and sneezing for 2 days, no fever"
    ]
    for case in test_cases:
        print("\n" + "=" * 50)
        print("INPUT:", case)
        print("OUTPUT:", run_triage(case))