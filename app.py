import streamlit as st
import pandas as pd
from datetime import datetime, date
import database as db

st.set_page_config(page_title="Medicare Assist AI", page_icon="🏥", layout="wide")

# ---------------------- Initialize Database ----------------------
db.init_db()

# ---------------------- Simple Rule-Based Symptom Checker ----------------------
SYMPTOM_DB = {
    "fever": {"advice": "Stay hydrated, rest, monitor temperature. See a doctor if fever exceeds 103°F or lasts >3 days.", "severity": "Moderate"},
    "headache": {"advice": "Rest in a dark quiet room, stay hydrated. Seek care if sudden/severe or with vision changes.", "severity": "Low"},
    "cough": {"advice": "Warm fluids, honey, rest. See a doctor if cough persists >2 weeks or blood is present.", "severity": "Low"},
    "chest pain": {"advice": "⚠️ Seek EMERGENCY care immediately. Could indicate a cardiac issue.", "severity": "High"},
    "shortness of breath": {"advice": "⚠️ Seek EMERGENCY care immediately if severe.", "severity": "High"},
    "stomach ache": {"advice": "Avoid heavy/spicy food, stay hydrated. See a doctor if pain is severe or persistent.", "severity": "Low"},
     "stomach pain": {"advice": "Avoid heavy/spicy food, stay hydrated. See a doctor if pain is severe or persistent.", "severity": "Low"},
    "abdominal pain": {"advice": "Avoid heavy/spicy food, stay hydrated. See a doctor if pain is severe or persistent.", "severity": "Low"},
    "fatigue": {"advice": "Ensure proper sleep, nutrition, and hydration. Consult a doctor if persistent.", "severity": "Low"},
    "sore throat": {"advice": "Warm salt water gargle, fluids. See a doctor if it lasts more than a week.", "severity": "Low"},
    "dizziness": {"advice": "Sit/lie down immediately, hydrate. Seek care if fainting or repeated episodes occur.", "severity": "Moderate"},
    "rash": {"advice": "Avoid scratching, keep area clean. See a dermatologist if it spreads or worsens.", "severity": "Low"},
}

def analyze_symptoms(text):
    text = text.lower()
    found = []
    for symptom, info in SYMPTOM_DB.items():
        if symptom in text:
            found.append((symptom, info))
    return found

def get_overall_severity(found_symptoms):
    if not found_symptoms:
        return "Unknown"
    levels = [s[1]["severity"] for s in found_symptoms]
    if "High" in levels:
        return "High"
    elif "Moderate" in levels:
        return "Moderate"
    return "Low"

# ---------------------- Sidebar Navigation ----------------------
st.sidebar.title("🏥 Medicare Assist AI")
page = st.sidebar.radio(
    "Navigate",
    ["🏠 Home", "🤒 Symptom Checker", "📋 Patient Records", "💊 Medication Reminder", "📊 Dashboard", "ℹ️ About"]
)

# ---------------------- HOME ----------------------
if page == "🏠 Home":
    st.title("🏥 Medicare Assist AI")
    st.subheader("Your Smart Healthcare Companion")
    st.markdown("""
    Welcome to **Medicare Assist AI** — a smart assistant designed to help patients:
    - Check symptoms and get preliminary advice
    - Maintain patient health records (saved permanently in database)
    - Set medication reminders
    - View a health dashboard

    ⚠️ **Disclaimer:** This tool provides general guidance only and is **not a substitute 
    for professional medical diagnosis**. Always consult a certified doctor for medical concerns.
    """)
    patients = db.get_all_patients()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Patients", len(patients))
    col2.metric("Symptoms Tracked", len(SYMPTOM_DB))
    col3.metric("System Status", "🟢 Active")

# ---------------------- SYMPTOM CHECKER ----------------------
elif page == "🤒 Symptom Checker":
    st.title("🤒 AI Symptom Checker")
    st.write("Describe your symptoms below (e.g., *I have fever and headache*)")

    user_input = st.text_area("Enter your symptoms:", placeholder="I am experiencing fever and cough...")

    if st.button("🔍 Analyze Symptoms"):
        if user_input.strip() == "":
            st.warning("Please enter your symptoms.")
        else:
            results = analyze_symptoms(user_input)

            if results:
                overall = get_overall_severity(results)
                color = {"High": "🔴", "Moderate": "🟠", "Low": "🟢"}[overall]
                st.markdown(f"### Overall Severity: {color} **{overall}**")

                for symptom, info in results:
                    with st.expander(f"🩺 {symptom.title()}"):
                        st.write(f"**Severity:** {info['severity']}")
                        st.write(f"**Advice:** {info['advice']}")

                if overall == "High":
                    st.error("⚠️ Your symptoms may be serious. Please seek immediate medical attention or call emergency services.")
            else:
                st.info("No matching symptoms found in our database. Please consult a doctor for a proper diagnosis.")

    st.divider()
    st.caption("Available symptoms in database: " + ", ".join(SYMPTOM_DB.keys()))

# ---------------------- PATIENT RECORDS (Now using SQLite) ----------------------
elif page == "📋 Patient Records":
    st.title("📋 Patient Records")
    st.caption("💾 Data is now saved permanently in a SQLite database (medicare.db)")

    with st.form("patient_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Patient Name")
            age = st.number_input("Age", min_value=0, max_value=120, step=1)
        with col2:
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            severity = st.selectbox("Condition Severity", ["Low", "Moderate", "High"])

        symptoms = st.text_input("Symptoms")
        submitted = st.form_submit_button("➕ Add Patient Record")

        if submitted:
            if name.strip() == "":
                st.warning("Please enter patient name.")
            else:
                db.add_patient(name, age, gender, symptoms, severity)
                st.success(f"✅ Record added for {name}")
                st.rerun()

    st.divider()
    st.subheader("All Records")
    patients = db.get_all_patients()

    if patients:
        df = pd.DataFrame(patients, columns=["ID", "Name", "Age", "Gender", "Symptoms", "Severity", "Date"])
        st.dataframe(df.drop(columns=["ID"]), use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Records as CSV", csv, "patient_records.csv", "text/csv")

        st.divider()
        st.subheader("🗑️ Delete a Record")
        delete_options = {f"{row[1]} (ID: {row[0]})": row[0] for row in patients}
        selected = st.selectbox("Select patient to delete", list(delete_options.keys()))
        if st.button("Delete Selected Record"):
            db.delete_patient(delete_options[selected])
            st.success("Record deleted.")
            st.rerun()
    else:
        st.info("No patient records yet. Add one above.")

# ---------------------- MEDICATION REMINDER (Now using SQLite) ----------------------
elif page == "💊 Medication Reminder":
    st.title("💊 Medication Reminder")
    st.caption("💾 Data is now saved permanently in a SQLite database (medicare.db)")

    with st.form("med_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            med_name = st.text_input("Medicine Name")
        with col2:
            dosage = st.text_input("Dosage (e.g., 500mg)")
        with col3:
            timing = st.time_input("Reminder Time")
        freq = st.selectbox("Frequency", ["Once daily", "Twice daily", "Thrice daily", "As needed"])
        add_med = st.form_submit_button("➕ Add Reminder")

        if add_med and med_name.strip():
            db.add_medication(med_name, dosage, timing.strftime("%H:%M"), freq)
            st.success(f"✅ Reminder added for {med_name}")
            st.rerun()

    st.divider()
    st.subheader("Your Reminders")
    medications = db.get_all_medications()

    if medications:
        for med in medications:
            med_id, medicine, dosage, time_str, frequency = med
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1])
            col1.write(f"**{medicine}**")
            col2.write(dosage)
            col3.write(f"⏰ {time_str}")
            col4.write(frequency)
            if col5.button("🗑️", key=f"del_{med_id}"):
                db.delete_medication(med_id)
                st.rerun()
    else:
        st.info("No medication reminders set yet.")

# ---------------------- DASHBOARD ----------------------
elif page == "📊 Dashboard":
    st.title("📊 Health Dashboard")
    patients = db.get_all_patients()

    if patients:
        df = pd.DataFrame(patients, columns=["ID", "Name", "Age", "Gender", "Symptoms", "Severity", "Date"])
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Severity Distribution")
            severity_counts = df["Severity"].value_counts()
            st.bar_chart(severity_counts)

        with col2:
            st.subheader("Gender Distribution")
            gender_counts = df["Gender"].value_counts()
            st.bar_chart(gender_counts)

        st.subheader("Age Distribution")
        st.bar_chart(df.set_index("Name")["Age"])

        st.subheader("Recent Records")
        st.dataframe(df.drop(columns=["ID"]).head(5), use_container_width=True)
    else:
        st.info("No data available yet. Add patient records to see analytics.")

# ---------------------- ABOUT ----------------------
elif page == "ℹ️ About":
    st.title("ℹ️ About Medicare Assist AI")
    st.markdown("""
    **Medicare Assist AI** is a healthcare support system built using **Python, Streamlit, and SQLite**.

    ### Features:
    - 🤒 Rule-based Symptom Checker
    - 📋 Patient Record Management (persistent SQLite storage)
    - 💊 Medication Reminders (persistent SQLite storage)
    - 📊 Health Analytics Dashboard

    ### Tech Stack:
    - Python
    - Streamlit
    - SQLite (Database)
    - Pandas

    ### Developer Notes:
    This is a demo/academic project. For production healthcare use, integrate with:
    - A real medical NLP/ML model
    - A production-grade database (PostgreSQL/MongoDB)
    - HIPAA-compliant hosting
    - Authentication system

    ---
    ⚠️ **Disclaimer:** Not a substitute for professional medical advice.
    """)
