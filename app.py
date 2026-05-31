import streamlit as st
import sqlite3
import pandas as pd
import re
from datetime import date
import base64
from datetime import date, timedelta
from model import predict_health


# -----------------------------
# IMAGE TO BASE64
# -----------------------------
def get_base64(file_path):
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

bg_img = get_base64("doctor.jpeg")


# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(page_title="Health Prediction Application", layout="centered")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #F3E8FF, #E9D5FF);
}

.stDeployButton {
    display: none;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# 👇 YOUR APP STARTS HERE
 

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>

.main {
    background-color: #f6ADC6;
}
.stApp {
    background-color: #ADADC9;
}

.title {
    text-align: center;
    color: #0d6efd;
    font-size: 45px;
    font-weight: bold;
}

.subtitle {
    text-align: center;
    color: gray;
    font-size: 18px;
    margin-bottom: 25px;
}

.stButton > button {
    background-color: #0d6efd;
    color: white;
    border-radius: 10px;
    height: 45px;
    width: 100%;
    font-size: 16px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #084298;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------
# SESSION STATE
# -----------------------------
if "started" not in st.session_state:
    st.session_state.started = False


# -----------------------------
# WELCOME PAGE
# -----------------------------
if not st.session_state.started:

    st.markdown(f"""
    <style>
    .welcome {{
        background-image: url("data:image/jpg;base64,{bg_img}");
        background-size: cover;
        background-position: center;
        height: 100vh;
        width: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
        border-radius: 20px;
    }}

    .welcome-text {{
        color: white;
        font-size: 55px;
        font-weight: bold;
        text-align: center;
    }}
    </style>

    <div class="welcome">
        <div class="welcome-text">
            🏥 Health Prediction Application
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        if st.button("✨ Get Started >>"):
            st.session_state.started = True
            st.rerun()

    st.stop()


# -----------------------------
# MAIN TITLE
# -----------------------------
st.markdown("""
<div class="title">🏥 Patient Medical Records System</div>
""", unsafe_allow_html=True)


# -----------------------------
# DATABASE INIT
# -----------------------------
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
""")

conn.commit()
conn.close()


# -----------------------------
# ADD PATIENT
# -----------------------------
st.markdown("## ➕ Add Patient")

col1, col2 = st.columns(2)

with col1:
    fullname = st.text_input("👤 Full Name")

    from datetime import timedelta
    dob = st.date_input(
    "📅 Date of Birth",
    value=None,
    min_value=date(1900, 1, 1),
    max_value=date.today(),
    format="DD/MM/YYYY"
)
    email = st.text_input("📧 Email Address")


with col2:
    glucose = st.number_input("🩸 Glucose", min_value=0.0, format="%.2f")
    haemoglobin = st.number_input("❤️ Haemoglobin", min_value=0.0, format="%.2f")
    cholesterol = st.number_input("🧬 Cholesterol", min_value=0.0, format="%.2f")


if st.button("💾 Predict & Save"):

    if fullname.strip() == "":
        st.error("Enter Full Name")

    elif not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
        st.error("Enter Valid Email")

    elif dob > date.today():
        st.error("Invalid Date of Birth")

    else:
        remarks = predict_health(glucose, haemoglobin, cholesterol)

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO patients (fullname, dob, email, glucose, haemoglobin, cholesterol, remarks)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (fullname, str(dob), email, glucose, haemoglobin, cholesterol, remarks))

        conn.commit()
        conn.close()

        st.success("Patient Saved Successfully")
        st.info(f"Prediction: {remarks}")


# -----------------------------
# VIEW RECORDS
# -----------------------------
st.markdown("---")
st.markdown("## 📋 Patient Records")

conn = sqlite3.connect("database.db")
df = pd.read_sql("SELECT * FROM patients", conn)
conn.close()

st.dataframe(df, use_container_width=True)


# -----------------------------
# UPDATE PATIENT
# -----------------------------
st.markdown("---")
st.markdown("## ✏️ Update Patient")

col3, col4 = st.columns(2)

with col3:
    update_id = st.number_input("Patient ID", min_value=1, step=1)

with col4:
    new_glucose = st.number_input("New Glucose", min_value=0.0)
    new_haemoglobin = st.number_input("New Haemoglobin", min_value=0.0)
    new_cholesterol = st.number_input("New Cholesterol", min_value=0.0)


if st.button("🔄 Update Record"):

    remarks = predict_health(new_glucose, new_haemoglobin, new_cholesterol)

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE patients
    SET glucose=?, haemoglobin=?, cholesterol=?, remarks=?
    WHERE id=?
    """, (new_glucose, new_haemoglobin, new_cholesterol, remarks, update_id))

    conn.commit()
    conn.close()

    st.success("Record Updated Successfully")


# -----------------------------
# DELETE PATIENT
# -----------------------------
st.markdown("---")
st.markdown("## 🗑️ Delete Patient")

delete_id = st.number_input("Patient ID To Delete", min_value=1, step=1)

if st.button("❌ Delete Record"):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM patients WHERE id=?", (delete_id,))

    conn.commit()
    conn.close()

    st.success("Record Deleted Successfully")


 