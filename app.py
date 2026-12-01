import streamlit as st
import glob
from triage_engine import run_triage

st.set_page_config(page_title="AfyaBot Kenya", page_icon="🇰🇪")

# ===== LOGO PART - STARTS HERE =====
logo_files = glob.glob("**/afyabot_logo*", recursive=True)
if logo_files:
    logo_path = logo_files[0]
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image(logo_path, use_container_width=True)
else:
    st.markdown("<h1 style='text-align: center; color: #00843D;'>🇰🇪 AfyaBot 🇰🇪</h1>", unsafe_allow_html=True)
# ===== LOGO PART - ENDS HERE =====

st.markdown("<h3 style='text-align: center;'>AI Health Helper for Kenya</h3>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Check your symptoms early. Stay safe. Get help fast.</p>", unsafe_allow_html=True)
st.info("⚠️ **Disclaimer:** AfyaBot is NOT a doctor. It gives first-aid guidance only. If you feel very sick, go to hospital immediately.")

symptoms = st.text_input("What symptoms do you have? Example: fever + headache + joint pain")

# NEW - AGE DROPDOWN IN ORDER
age_group = st.selectbox(
    "How old is the patient?",
    ["Baby 0-4", "Child 5-12", "Teen 13-17", "Adult 18+"]
)

county = st.selectbox("Which County are you in?", ["Uasin Gishu (Eldoret)", "Nairobi", "Mombasa", "Kisumu", "Nakuru", "Kakamega", "Other"])

if st.button("✅ Check Symptoms", use_container_width=True):
    if not symptoms:
        st.warning("Please type your symptoms first!")
    else:
        with st.spinner("Asking AI..."):
            result = run_triage(symptoms, age_group)

        urgency = result.get("urgency", "High").upper()
        # Show label once only - no double MEDIUM RISK
        label = result.get('urgency_label', '')
        if urgency == "HIGH":
            st.error(f"🔴 {label}")
        elif urgency == "MEDIUM":
            st.warning(f"🟡 {label}")
        else:
            st.success(f"🟢 {label}")

        # AGE-SPECIFIC ADVICE - Nurse only for 12 and below, Health Guide for Teen & Adult
        age_advice = result.get("age_advice", "")
        if age_advice:
            st.info(f"**Advice for {age_group}:**\n\n{age_advice}")
        else:
            # Fallback if old engine - show generic by age
            if age_group == "Baby 0-4":
                st.info("**Advice for Baby 0-4:**\n\n👶 As your maternal / newborn nurse: Babies get sick FAST. Do NOT give medicine without a doctor. Check if baby is breastfeeding, check temperature, keep baby warm. If baby is not feeding, has fever, or is very sleepy — go to hospital IMMEDIATELY.")
            elif age_group == "Child 5-12":
                st.info("**Advice for Child 5-12:**\n\n🧒 As your child nurse: Keep your child resting, give clean water / fluids, check temperature. If worse, go to clinic within 24 hours.")
            elif age_group == "Teen 13-17":
                st.info("**Advice for Teen 13-17:**\n\nAs your health guide: Rest, drink water, and tell a parent / trusted adult. If pain gets worse or you feel dizzy — go to clinic today. A doctor can check you properly.")
            else:
                st.info("**Advice for Adult 18+:**\n\nAs your health guide: Rest, drink fluids, watch your symptoms. Avoid heavy work. If symptoms get worse or don't improve in 2 days, go to clinic to see a doctor.")

        st.write("**Possible Causes:**")
        for cause in result.get("possible_causes", []):
            st.write(f"- {cause}")

        st.write("**Advice & First-Aid Tips:**")
        for tip in result.get("first_aid_tips", []):
            st.write(f"- {tip}")

        if result.get("red_flags_checked"):
            st.write(f"**Red Flags to Watch For:** {result.get('red_flags_checked')}")

        if result.get("clinician_handoff"):
            st.info(f"**Clinician Handoff Note:** {result.get('clinician_handoff')}")

        if result.get("disclaimer"):
            st.caption(result.get("disclaimer"))
        st.subheader("🏥 Find Nearest Hospital")
        st.write(f"Showing hospitals near: **{county}**")
        search = county.split("(")[0].strip()
        maps_url = f"https://www.google.com/maps/search/hospital+near+{search}+Kenya"
        st.link_button("📍 Open Hospitals on Google Maps", maps_url, use_container_width=True)
        st.markdown("---")
        st.caption("⚠️ AfyaBot is for education only. If you feel very sick, go to hospital.")