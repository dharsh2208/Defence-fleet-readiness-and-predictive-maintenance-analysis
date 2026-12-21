import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Fleet Maintenance Risk", layout="centered")

clf = joblib.load("maintenance_model.pkl")
reg = joblib.load("downtime_model.pkl")
clf_cols = joblib.load("clf_columns.pkl")
reg_cols = joblib.load("reg_columns.pkl")

categories = [c.replace("equipment_category_", "") for c in clf_cols if c.startswith("equipment_category_")]

st.title("Fleet Readiness and Predictive Maintenance")
st.caption("Educational decision-support tool. Uses hybrid data (municipal fleet records plus synthetic fields). "
           "Maintenance approval remains with an authorised human reviewer.")

st.subheader("Enter asset details")
col1, col2 = st.columns(2)
with col1:
    category = st.selectbox("Equipment category", categories)
    age = st.number_input("Age (years)", 0.0, 30.0, 5.0, 0.1)
    hours = st.number_input("Operating hours", 0, 100000, 5000)
    days = st.number_input("Days since service", 0, 730, 60)
    faults = st.number_input("Faults in last 90 days", 0, 50, 1)
with col2:
    temp = st.slider("Temperature index", 0.0, 100.0, 50.0)
    vib = st.slider("Vibration index", 0.0, 100.0, 35.0)
    oil = st.slider("Oil quality score", 0.0, 100.0, 75.0)
    delay = st.number_input("Spare part delay (days)", 0, 120, 8)
    cost = st.number_input("Maintenance cost (last 12 months)", 0.0, 500000.0, 1500.0)
    downtime = st.number_input("Downtime hours (last 12 months)", 0.0, 9000.0, 400.0)

if st.button("Predict"):
    row = {
        "age_years": age, "operating_hours": hours, "days_since_service": days,
        "temperature_index": temp, "vibration_index": vib, "oil_quality_score": oil,
        "fault_count_90d": faults, "spare_part_delay_days": delay,
        "maintenance_cost": cost, "downtime_hours": downtime,
        "recent_fault": int(faults > 0), "serviced_last_30d": int(days <= 30),
        "hours_per_year": hours / (age + 1),
    }
    X = pd.DataFrame([row])
    for c in categories:
        X["equipment_category_" + c] = int(c == category)

    risk = clf.predict_proba(X[clf_cols])[0, 1]
    hours_pred = max(0.0, float(reg.predict(X[reg_cols])[0]))

    if risk >= 0.6:
        band = "High"
    elif risk >= 0.35:
        band = "Medium"
    else:
        band = "Low"

    st.subheader("Result")
    a, b, c = st.columns(3)
    a.metric("Maintenance risk (30 days)", f"{risk:.0%}")
    b.metric("Risk band", band)
    c.metric("Estimated downtime (hrs)", f"{hours_pred:,.0f}")
    st.progress(float(risk))
    st.info("Decision support only. A qualified person approves any maintenance action.")
