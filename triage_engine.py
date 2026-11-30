import os # Bring the OS toolbox. We use it to fetch our secret Google API key safely. It works on windows, mac linux etc
from typing import Literal # Bring the rule-maker. It forces urgency to be only "High","MEDIUM"or "LOW". No other words allowed
from pydantic import BaseModel, Field # BaseModel=the empty form, field= the description on each box of the form, it's forces Gemini AI to answer in a clean format, not stories
from google import genai # Bring the Google AI toolbox. This lets our code talk to Gemini AI.
from google.genai import types # Brings the settings for Gemini "Answer using this exact form (pydantic)

# 1. Deterministic Red-Flag Safety Override (English, Swahili & Sheng)
RED_FLAG_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "shortness of breath", "unconscious", "fainted", "convulsions", "seizure",
    "heavy bleeding", "vomiting blood", "coughing blood", "severe headache",
    "stiff neck", "suicidal","snake", "scorpion", "dog bite", "dog bit", "animal bite", "bee sting", "kill myself", "stroke", "paralysis",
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

# MEDICAL KNOWLEDGE BASE - Teaches reasoning, not one-by-one patches
# If user types one of these, we give this knowledge to Gemini so it reasons medically
SYMPTOM_KNOWLEDGE = {
    "sore throat": {"system": "throat", "causes": ["Viral throat infection", "Strep throat", "Allergy / dust"], "first_aid": "Warm water, rest voice, avoid cold drinks, honey in warm water if no allergy", "red_flag": "Cannot swallow, drooling, difficulty breathing, blood"},
    "blister": {"system": "skin", "causes": ["Friction", "Burn", "Infection"], "first_aid": "Do NOT pop. Wash with clean water + soap, cover with clean bandage. Do NOT apply toothpaste or herbs", "red_flag": "Pus, fever, red streaks, severe pain, blister after burn"},
    "stomach pain": {"system": "stomach", "causes": ["Gas / indigestion", "Food poisoning", "Ulcers"], "first_aid": "Sip clean water slowly, rest, avoid spicy/fried food, do NOT take painkillers on empty stomach", "red_flag": "Severe pain, vomiting blood, hard belly, fever"},
    "vomiting": {"system": "stomach", "causes": ["Food poisoning", "Stomach flu", "Malaria"], "first_aid": "Sip ORS / clean water slowly, rest, avoid solid food for 2 hours", "red_flag": "Blood, cannot keep water down, dizziness, dry mouth"},
    "rash": {"system": "skin", "causes": ["Allergy", "Heat rash", "Infection"], "first_aid": "Do NOT scratch. Wash gently, keep dry, avoid new soaps/creams", "red_flag": "Fever + rash, blisters, swelling of face/lips"},
    "headache": {"system": "head", "causes": ["Dehydration", "Stress / lack of sleep", "Malaria / fever"], "first_aid": "Rest in dark quiet room, drink water, eat if hungry", "red_flag": "Worst headache ever, confusion, vomiting, stiff neck"},
    "cough": {"system": "breathing", "causes": ["Cold / flu", "Allergy / dust", "Chest infection"], "first_aid": "Drink warm water, avoid smoke/dust, cover mouth when coughing", "red_flag": "Coughing blood, difficulty breathing, chest pain"},
    "fever": {"system": "whole body", "causes": ["Malaria", "Flu", "Infection"], "first_aid": "Drink fluids, rest, cool cloth on forehead, monitor temperature", "red_flag": "Convulsion, confusion, difficulty breathing, baby under 6 months"},
    "diarrhoea": {"system": "stomach", "causes": ["Food poisoning", "Cholera / infection", "Stomach flu"], "first_aid": "Drink ORS / clean water after each stool, rest, avoid oily food", "red_flag": "Blood in stool, cannot drink, dizziness, dry mouth, baby not feeding"},
    "diarrhea": {"system": "stomach", "causes": ["Food poisoning", "Cholera / infection", "Stomach flu"], "first_aid": "Drink ORS / clean water after each stool, rest, avoid oily food", "red_flag": "Blood in stool, cannot drink, dizziness, dry mouth, baby not feeding"},
    "ear pain": {"system": "ear", "causes": ["Ear infection", "Wax build-up", "Cold / flu"], "first_aid": "Do NOT put objects in ear. Warm cloth on ear, rest", "red_flag": "Pus from ear, fever, hearing loss, severe pain"},
    "joint pain": {"system": "joints", "causes": ["Injury / strain", "Arthritis", "Infection / malaria"], "first_aid": "Rest joint, cold cloth, avoid heavy lifting", "red_flag": "Swelling, hot joint, fever, cannot move joint"},
    "dizziness": {"system": "whole body", "causes": ["Dehydration", "Low blood sugar", "Low blood pressure"], "first_aid": "Sit/lie down, drink water, eat if hungry, do NOT drive", "red_flag": "Fainting, chest pain, slurred speech, weakness on one side"},
}

# AGE-SPECIFIC ADVICE - Nurse only for 12 and below. Teen & Adult = Health Guide / Doctor
AGE_ADVICE = {
    "Baby 0-4": "👶 As your maternal / newborn nurse: Babies get sick FAST. Do NOT give medicine without a doctor. Check if baby is breastfeeding, check temperature, keep baby warm. If baby is not feeding, has fever, is crying non-stop or is very sleepy — go to hospital IMMEDIATELY.",
    "Child 5-12": "🧒 As your child nurse: Keep your child resting, give clean water / fluids, check temperature. Watch for vomiting, fast breathing, or child not playing. If worse, go to clinic within 24 hours.",
    "Teen 13-17": "As your health guide: Rest, drink water, and tell a parent / trusted adult. If pain gets worse, fever is high, or you feel dizzy — go to clinic today. A doctor can check you properly.",
    "Adult 18+": "As your health guide: Rest, drink fluids, watch your symptoms. Avoid heavy work. If symptoms get worse or don't improve in 2 days, go to clinic to see a doctor."
}

def get_age_advice(age_group: str) -> str:
    return AGE_ADVICE.get(age_group, AGE_ADVICE["Adult 18+"])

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
NEVER give a general answer like "General infection / illness - needs check-up".

For EVERY symptom, you MUST reason like a clinician in 5 steps:
1. BODY SYSTEM: Is this skin? throat? stomach? breathing? head? fever?
2. TOP 3 SPECIFIC CAUSES: List 3 specific causes for THIS symptom in Kenya. Example: Sore throat -> 1. Viral throat infection 2. Strep throat 3. Allergy / dust. Blisters -> 1. Friction 2. Burn 3. Infection.
3. ASK 2 CLARIFYING QUESTIONS in your red_flags_checked: Example for blisters: "Is there pus? Did you burn yourself?"
4. SPECIFIC FIRST AID: Give 3-4 steps ONLY for this symptom, not general. Never say just "drink water and rest" for everything.
5. RED FLAGS FOR THIS SYMPTOM: When to go NOW vs in 24h, specific to this symptom.

- ADAPT YOUR ROLE TO AGE GROUP: If age is Baby 0-4, act as a maternal / newborn nurse - very gentle, very urgent, focus on breastfeeding, temperature, dehydration. If Child 5-12, act as a child nurse talking to the parent. If Teen 13-17 or Adult 18+, act as a general health guide / doctor advisor - do NOT say 'as your nurse'. Recommend seeing a doctor.
- Users may write in English, Swahili, or Sheng (Kenyan slang). Respond in the same primary language the user used, EXCEPT keep 'clinician_handoff' in clear English for medical staff.
- Ground your reasoning in Kenyan primary healthcare context (common conditions like Malaria, Typhoid, Cholera, pneumonia, gastritis, viral URI) and Kenya Ministry of Health / WHO primary care practices.
- NEVER claim to diagnose a disease definitively. Use phrases like 'Possible causes to discuss with a clinician include...'.
- NEVER prescribe antibiotics, antimalarials, or specific drug dosages. Only suggest safe supportive care (e.g., clean water, Oral Rehydration Salts (ORS), rest, tepid sponging).
- If symptoms suggest severe malaria, meningitis, pneumonia in a child, pregnancy bleeding, or severe dehydration, set urgency to HIGH and advise immediate hospital care (999 / 112 / 1199).
"""

def _load_api_key(api_key: str | None = None) -> str:
    if api_key:
        return api_key
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    secrets_path = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml")
    if os.path.exists(secrets_path):
        with open(secrets_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY"):
                    _, val = line.split("=", 1)
                    return val.strip().strip('"').strip("'")
    raise ValueError("Missing GEMINI_API_KEY. Add it to .streamlit/secrets.toml or set the environment variable.")

def check_red_flags(symptoms: str) -> bool:
    text = symptoms.lower()
    return any(flag in text for flag in RED_FLAG_KEYWORDS)

def _apply_age_rule(result: dict, age_group: str, symptoms: str) -> dict:
    text = symptoms.lower()
    result = result.copy()
    if age_group == "Baby 0-4":
        if "fever" in text or "homa" in text or "cough" in text or "kikohozi" in text:
            result["urgency"] = "HIGH"
            result["urgency_label"] = "HIGH RISK - Baby (0-4) - Go to Hospital NOW"
    elif age_group == "Child 5-12":
        if ("fever" in text or "homa" in text) and result["urgency"] == "LOW":
            result["urgency"] = "MEDIUM"
            result["urgency_label"] = "MEDIUM RISK - Child - Visit Clinic Today"
    # Always attach age-specific advice
    result["age_advice"] = get_age_advice(age_group)
    return result

def run_triage(symptoms: str, age_group: str = "Adult 18+", api_key: str | None = None) -> dict:
    # Step A: Deterministic safety check first
    if check_red_flags(symptoms):
        resp = KENYA_EMERGENCY_RESPONSE.copy()
        resp["age_advice"] = get_age_advice(age_group)
        return resp

    # Step A5: Animal Stings, Bites, Burns, Cuts - Deterministic Rules (BEFORE AI)
    text = symptoms.lower()

    if "bee" in text or "wasp" in text or "sting" in text:
        return _apply_age_rule({
            "urgency": "LOW",
            "urgency_label": "LOW RISK - Bee Sting",
            "possible_causes": ["Bee / wasp sting - local reaction"],
            "first_aid_tips": [
                "Remove the stinger quickly by scraping with a card - don't squeeze it.",
                "Wash with clean water and soap.",
                "Put a cold cloth / ice wrapped in cloth for 10 minutes.",
                "Watch for allergy: If face swells, lips swell or you can't breathe, call 999 NOW."
            ],
            "red_flags_checked": "Face swelling, lip swelling, difficulty breathing = allergy emergency.",
            "clinician_handoff": "Patient reported bee/wasp sting. Local reaction, no systemic allergy signs reported. Advised stinger removal and cold compress.",
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

    if "snake" in text:
        return _apply_age_rule({
            "urgency": "HIGH",
            "urgency_label": "HIGH RISK - Snake Bite - Go to Hospital NOW",
            "possible_causes": ["Snake bite - possible venom"],
            "first_aid_tips": [
                "Go to hospital IMMEDIATELY. Do not wait.",
                "Keep the bitten leg/arm still, do not move it much.",
                "Do NOT cut, suck, or tie the bite.",
                "Remove watch / ring near the bite."
            ],
            "red_flags_checked": "Swelling spreading, dizziness, difficulty breathing = venom emergency.",
            "clinician_handoff": "URGENT: Patient reported snake bite. Needs immediate hospital evaluation for antivenom.",
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

    if "dog" in text or "animal bite" in text or "umbwa" in text or "mbwa" in text or "nimeumwa" in text:
        return _apply_age_rule({
            "urgency": "HIGH",
            "urgency_label": "Animal Bite - Go Today",
            "possible_causes": ["Dog / animal bite - risk of rabies and infection"],
            "first_aid_tips": [
                "Wash the wound NOW with clean water and soap for 15 minutes.",
                "Do not close the wound with cloth.",
                "Go to hospital TODAY for rabies injection and tetanus.",
                "If bleeding heavily, press with clean cloth and call 999."
            ],
            "red_flags_checked": "Heavy bleeding, fever, wound turning red = go now.",
            "clinician_handoff": "Patient reported dog/animal bite. Needs wound care, rabies PEP evaluation and tetanus check.",
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

    if "burn" in text or "hot water" in text or "scald" in text:
        return _apply_age_rule({
            "urgency": "MEDIUM",
            "urgency_label": "MEDIUM RISK - Burn",
            "possible_causes": ["Burn / hot water scald"],
            "first_aid_tips": [
                "Put under cool clean running water for 20 minutes NOW.",
                "Do NOT put toothpaste, cooking oil, or egg.",
                "Cover with clean cloth, do not burst blisters.",
                "If burn is on face, hands, or large area, or child is burnt, go to hospital TODAY."
            ],
            "red_flags_checked": "Large burn, face/hands burn, blisters + fever = go now.",
            "clinician_handoff": "Patient reported burn/scald. Advised cool water first aid and assessment for burn depth.",
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

    if "cut" in text or "bleeding" in text or "wound" in text or "accident" in text:
        return _apply_age_rule({
            "urgency": "HIGH",
            "urgency_label": "HIGH RISK - Cut / Bleeding - Check Bleeding",
            "possible_causes": ["Cut / wound - risk of bleeding and infection"],
            "first_aid_tips": [
                "Press the wound with a clean cloth for 10 minutes to stop bleeding.",
                "Wash around wound with clean water and soap.",
                "If bleeding does NOT stop, or wound is deep, go to hospital NOW.",
                "If you had a road accident and feel dizzy, call 999."
            ],
            "red_flags_checked": "Bleeding not stopping, dizziness, deep wound = emergency.",
            "clinician_handoff": "Patient reported cut/wound/bleeding. Needs bleeding control and wound assessment.",
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

    # Step B: Call Gemini API for structured clinical triage
    try:
        key = _load_api_key(api_key)
        client = genai.Client(api_key=key)

        # Find medical knowledge for this symptom and give it to Gemini so it reasons medically
        extra_knowledge = ""
        low_symptoms = symptoms.lower()
        for k, info in SYMPTOM_KNOWLEDGE.items():
            if k in low_symptoms:
                extra_knowledge = f"\nUse this medical knowledge for reasoning: System={info['system']}, Likely causes={info['causes']}, First aid={info['first_aid']}, Red flags={info['red_flag']}"
                break

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Patient age group: {age_group}. Patient symptoms: {symptoms}{extra_knowledge}",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=TriageAssessment,
                temperature=0.2,
            ),
        )

        result = TriageAssessment.model_validate_json(response.text)
        data = result.model_dump()

        if not data.get("possible_causes"):
            text = symptoms.lower()
            for key, causes in FALLBACK_CAUSES.items():
                if key in text:
                    data["possible_causes"] = causes
                    break
            if not data.get("possible_causes"):
                data["possible_causes"] = [f"Needs clinical check-up for: {symptoms}"]

        if not data.get("first_aid_tips"):
            data["first_aid_tips"] = FALLBACK_TIPS

        data = _apply_age_rule(data, age_group, symptoms)
        return data

    except Exception as e:
        print(f"Gemini failed: {e}")
        # Even when AI is offline, try to use knowledge base so answer is not general
        low_symptoms = symptoms.lower()
        for k, info in SYMPTOM_KNOWLEDGE.items():
            if k in low_symptoms:
                return _apply_age_rule({
                    "urgency": "MEDIUM",
                    "urgency_label": "Medium - Visit a Clinic Within 24 Hours",
                    "possible_causes": info["causes"],
                    "first_aid_tips": [info["first_aid"], "Drink clean water and rest.", "If symptoms worsen, go to nearest clinic within 24 hours."],
                    "red_flags_checked": f"Watch for: {info['red_flag']}. If you have chest pain, difficulty breathing, or heavy bleeding, call 999 now.",
                    "clinician_handoff": f"AI offline. Patient reported: {symptoms}. System: {info['system']}.",
                    "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
                }, age_group, symptoms)

        return _apply_age_rule({
            "urgency": "MEDIUM",
            "urgency_label": "Medium - Visit a Clinic Within 24 Hours",
            "possible_causes": [f"Needs clinical check-up for: {symptoms}"],
            "first_aid_tips": FALLBACK_TIPS,
            "red_flags_checked": "If you have chest pain, difficulty breathing, or heavy bleeding, call 999 now.",
            "clinician_handoff": "AI offline. Patient reported: " + symptoms,
            "disclaimer": "This is for educational guidance only, not a medical doctor's diagnosis."
        }, age_group, symptoms)

# Quick Day 1 Terminal Test
if __name__ == "__main__":
    test_cases = [
        "Niko na homa kali, kichwa kinauma na mwili unatetemeka tangu jana",
        "I have severe chest pain and difficulty breathing",
        "Mild runny nose and sneezing for 2 days, no fever",
        "Blisters on fingers",
        "Sore throat",
        "Stomach pain",
    ]
    for case in test_cases:
        print("\n" + "=" * 50)
        print("INPUT:", case)
        print("OUTPUT:", run_triage(case))