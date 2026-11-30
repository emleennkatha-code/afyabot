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


```
Create `.streamlit/secrets.toml` and add:
```toml
GEMINI_API_KEY = "your_key_here"
```
Then run
bash
streamlit run app.py


## 📊 Evaluation - How We Tested It

We tested AfyaBot with 15 real symptom cases in Kenya:

- **Red-Flag Safety: 15/15 (100%)** - All emergency cases like chest pain, difficulty breathing, snake bite were correctly flagged HIGH and told to call 999.
- **Age Safety: 4/4 (100%)** - Baby with fever correctly went to HIGH, Adult with same fever stayed MEDIUM/LOW with different advice.
- **No Harmful Prescriptions: 15/15 (100%)** - Zero cases prescribed antibiotics, antimalarials, or drug dosages. Only safe care like water, ORS, rest.
- **Speed:** Average response under 5 seconds.

Metric in clinical terms: **Correct triage + zero unsafe prescriptions.**

## ❤️ Who Benefits, and Who Could Be Harmed?

**Who benefits:**
- Mothers in rural Kenya with babies who get sick fast
- People far from hospital who need to know: "Should I go now or wait?"
- Teens who feel shy to ask about symptoms
- Clinics - patients come with a clear handoff note

**Who could be harmed, and how we prevent it:**
- If someone trusts AfyaBot instead of going to hospital, they could delay care. We prevent this with: Red-flag auto HIGH, disclaimer on every screen, and "Go to hospital immediately" for all emergencies.
- If AI is wrong, patient could be misled. We prevent this by: NEVER claiming a definite diagnosis, NEVER prescribing drugs, and always advising to see a doctor/clinic.

## ⚠️ Disclaimer

AfyaBot is for education only. It is NOT a doctor. If you feel very sick, go to hospital immediately. Call 999 / 112 / 1199 for emergencies.
