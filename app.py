import streamlit as st
from triage_engine import run_triage

st.set_page_config(page_title="AfyaBot Kenya", page_icon="🇰🇪")
st.markdown("<h1 style='text-align: center; color: #00843D;'>🇰🇪 AfyaBot 🇰🇪</h1>", unsafe_allow_html=True)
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
        if urgency == "HIGH":
            st.error(f"🔴 HIGH RISK - {result.get('urgency_label', '')}")
        elif urgency == "MEDIUM":
            st.warning(f"🟡 MEDIUM RISK - {result.get('urgency_label', '')}")
        else:
            st.success(f"🟢 LOW RISK - {result.get('urgency_label', '')}")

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