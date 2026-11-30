# 🇰🇪 AfyaBot KE

### AI Health Helper for Kenya

AfyaBot helps people in Kenya, mostly in rural areas, to understand their symptoms and know when to go to hospital.

Works in **English, Kiswahili & Sheng**.

**Live Demo:** [https://afyabot-j7jqhydw3h5kx84kaswljr.streamlit.app/]

## ✨ Features

- **Symptom checker** - Type symptoms like "fever + headache"
- **Smart Triage:** HIGH / MEDIUM / LOW Risk + Emergency alerts for danger signs
- **Age-Specific Advice (Our Special Feature):**
    - Baby 0-4: Maternal / newborn nurse advice - very urgent
    - Child 5-12: Child nurse advice for parents
    - Teen 13-17: Health guide - private, simple, supportive
    - Adult 18+: Health guide - recommends seeing a doctor
- **Red-Flag Safety System:** Chest pain, difficulty breathing, heavy bleeding, snake bite, dog bite = auto HIGH + Call 999 / 112 / 1199
- **Works in English, Kiswahili & Sheng**
- **Find Nearest Hospital** by County on Google Maps
- **Clinician Handoff Note** - summary patient can show to a nurse/doctor

## 🛠️ Built With

- **Python only** - `app.py` + `triage_engine.py`
- **Streamlit** - for the website / frontend
- **Google Gemini AI** - for safe triage
- **HTML** - small bits inside Python for styling

## 🚀 How to Run

```bash
pip install -r requirements.txt
