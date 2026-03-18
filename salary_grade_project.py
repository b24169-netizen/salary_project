import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="HR Salary & KPI Tool", layout="wide")

st.title("💼 HR Salary Structure & KPI Automation Tool")

# =========================
# Sidebar Inputs
# =========================
st.sidebar.header("⚙️ Settings")

basic_percent = st.sidebar.slider("Basic %", 40, 50, 45)
hra_percent = st.sidebar.slider("HRA %", 15, 30, 20)
pf_percent = 12

night_allowance = st.sidebar.number_input("Night Allowance (₹)", value=3000)
incentive_high = st.sidebar.number_input("High Performance Incentive (₹)", value=5000)
incentive_mid = st.sidebar.number_input("Mid Performance Incentive (₹)", value=3000)

# =========================
# Manual Calculator
# =========================
st.header("🧮 Salary Calculator")

col1, col2 = st.columns(2)

with col1:
    emp_name = st.text_input("Employee Name")
    ctc = st.number_input("Monthly CTC (₹)", min_value=0)

if ctc > 0:
    basic = ctc * basic_percent / 100
    hra = ctc * hra_percent / 100
    special = ctc - basic - hra
    pf = basic * pf_percent / 100
    total_salary = basic + hra + special + night_allowance

    st.subheader("💰 Salary Breakdown")
    st.write(f"Basic: ₹{basic:.2f}")
    st.write(f"HRA: ₹{hra:.2f}")
    st.write(f"Special Allowance: ₹{special:.2f}")
    st.write(f"PF: ₹{pf:.2f}")
    st.write(f"Night Allowance: ₹{night_allowance}")
    st.write(f"Total Salary: ₹{total_salary:.2f}")

# =========================
# KPI Calculator
# =========================
st.header("📊 KPI Incentive Calculator")

col1, col2 = st.columns(2)

with col1:
    accuracy = st.slider("Scheduling Accuracy (%)", 0, 100, 80)
    error_rate = st.slider("Error Rate (%)", 0, 100, 10)
    satisfaction = st.slider("Client Satisfaction (out of 10)", 0, 10, 7)
    attendance = st.slider("Attendance (%)", 0, 100, 90)

score = (accuracy * 0.3) + ((100 - error_rate) * 0.2) + (satisfaction * 5 * 0.3) + (attendance * 0.2)

if score >= 85:
    incentive = incentive_high
elif score >= 70:
    incentive = incentive_mid
else:
    incentive = 1000

st.subheader("📈 KPI Result")
st.write(f"Score: {score:.2f}")
st.write(f"Incentive: ₹{incentive}")

# =========================
# File Upload Processing
# =========================
st.header("📂 Bulk Employee Processing")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)

    # Expect columns: Name, CTC, Accuracy, Error, Satisfaction, Attendance
    try:
        df["Basic"] = df["CTC"] * basic_percent / 100
        df["HRA"] = df["CTC"] * hra_percent / 100
        df["Special"] = df["CTC"] - df["Basic"] - df["HRA"]
        df["PF"] = df["Basic"] * pf_percent / 100
        df["Total Salary"] = df["Basic"] + df["HRA"] + df["Special"] + night_allowance

        # KPI Score
        df["Score"] = (
            df["Accuracy"] * 0.3 +
            (100 - df["Error"]) * 0.2 +
            df["Satisfaction"] * 5 * 0.3 +
            df["Attendance"] * 0.2
        )

        def calc_incentive(score):
            if score >= 85:
                return incentive_high
            elif score >= 70:
                return incentive_mid
            else:
                return 1000

        df["Incentive"] = df["Score"].apply(calc_incentive)

        st.success("✅ File processed successfully")
        st.dataframe(df)

        # Download file
        output = BytesIO()
        df.to_excel(output, index=False)
        st.download_button(
            label="📥 Download Processed File",
            data=output.getvalue(),
            file_name="Processed_Salary_Data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        st.error("⚠️ Please ensure correct column names:")
        st.write("Required: Name, CTC, Accuracy, Error, Satisfaction, Attendance")
