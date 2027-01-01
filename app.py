import os
import pandas as pd
import streamlit as st
import plotly.express as px
from database import create_database, load_data, DB_NAME
from analytics import *

# Auto-create the database if it doesn't exist (needed for Docker / cloud)
if not os.path.exists(DB_NAME):
    create_database()

st.set_page_config(page_title="Smart Energy Platform", layout="wide")
st.title("⚡ Smart Energy Monitoring & Analytics Platform")

# ---------- Data source: SQLite (default) or uploaded CSV ----------
st.sidebar.header("Data source")
uploaded = st.sidebar.file_uploader("Upload CSV (timestamp, device, kwh)", type="csv")

REAL_CSV = "sample_data/real_readings.csv"
use_real = st.sidebar.checkbox("Use real dataset (UCI household)")

if uploaded is not None:
    raw = pd.read_csv(uploaded)
    if not {"timestamp", "device", "kwh"}.issubset(raw.columns):
        st.error("CSV must have the columns: timestamp, device, kwh")
        st.stop()
    raw["timestamp"] = pd.to_datetime(raw["timestamp"])
    df = raw
elif use_real and os.path.exists(REAL_CSV):
    df = pd.read_csv(REAL_CSV, parse_dates=["timestamp"])
else:
    df = load_data()

df = add_time_columns(df)

st.sidebar.download_button(
    "Download data as CSV",
    df[["timestamp", "device", "kwh"]].to_csv(index=False),
    file_name="energy_data.csv",
    mime="text/csv",
)

# ---------- Filter ----------
devices = st.sidebar.multiselect(
    "Select devices", df["device"].unique(), default=df["device"].unique()
)
df = df[df["device"].isin(devices)]

if df.empty:
    st.warning("Select at least one device.")
    st.stop()

# ---------- Key metrics ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Usage", f"{df['kwh'].sum():.1f} kWh")
c2.metric("Estimated Cost", f"₹{total_cost(df):.0f}")
c3.metric("Monthly Estimate", f"{estimate_monthly_consumption(df):.0f} kWh")
c4.metric("Next Week Forecast", f"{predict_next_week(df):.1f} kWh")
st.info(f"Peak usage hour: {peak_hour(df)}:00")

# ---------- Charts ----------
st.subheader("Daily Consumption")
st.plotly_chart(px.line(daily_usage(df), x="date", y="kwh"), width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Usage by Device")
    st.plotly_chart(px.pie(usage_by_device(df), names="device", values="kwh"),
                    width="stretch")
with right:
    st.subheader("Average Usage by Hour")
    st.plotly_chart(px.bar(hourly_pattern(df), x="hour", y="kwh"),
                    width="stretch")

# ---------- Anomalies ----------
st.subheader("🚨 Unusual Consumption Days")
anomalies = detect_anomalies(df)
if anomalies.empty:
    st.success("No anomalies detected.")
else:
    st.warning(f"{len(anomalies)} unusual day(s) found")
    st.dataframe(anomalies)