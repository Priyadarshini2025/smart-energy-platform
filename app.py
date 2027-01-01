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

# ---------- Data source ----------
REAL_CSV = "sample_data/real_readings.csv"

st.sidebar.header("Data source")
uploaded = st.sidebar.file_uploader("Upload CSV (timestamp, device, kwh)", type="csv")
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
    if use_real:
        st.sidebar.warning("Real dataset file not found. Using simulated data.")
    df = load_data()

df = add_time_columns(df)

st.sidebar.download_button(
    "Download data as CSV",
    df[["timestamp", "device", "kwh"]].to_csv(index=False),
    file_name="energy_data.csv",
    mime="text/csv",
)

# ---------- Filters ----------
devices = st.sidebar.multiselect(
    "Select devices", df["device"].unique(), default=df["device"].unique()
)
budget = st.sidebar.number_input("Monthly budget (₹)", min_value=100,
                                 value=5000, step=500)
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

# ---------- Budget alert ----------
status = budget_status(df, budget)
st.progress(min(status["percent"] / 100, 1.0))
msg = (f"Projected monthly cost: ₹{status['projected_cost']:.0f} "
       f"({status['percent']:.0f}% of your ₹{budget} budget)")
if status["level"] == "over":
    st.error("🚨 Over budget! " + msg)
elif status["level"] == "warning":
    st.warning("⚠️ Close to your budget. " + msg)
else:
    st.success("✅ Within budget. " + msg)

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

# ---------- Forecast ----------
st.subheader("📈 7-Day Forecast (Regression Model)")
result = forecast_next_week(df)
if result is None:
    st.info("The forecast model needs at least 21 days of data.")
else:
    hist = daily_usage(df).copy()
    hist["date"] = pd.to_datetime(hist["date"])
    hist["type"] = "Actual"
    fc = result["forecast"].copy()
    fc["type"] = "Forecast"
    st.plotly_chart(
        px.line(pd.concat([hist, fc]), x="date", y="kwh", color="type"),
        width="stretch",
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Model error (MAE)", f"{result['mae']:.1f} kWh/day")
    m2.metric("Model error (MAPE)", f"{result['mape']:.1f} %")
    m3.metric("Baseline error (simple average)",
              f"{result['baseline_mae']:.1f} kWh/day")
    if result["mae"] < result["baseline_mae"]:
        st.success("The regression model beats the simple-average baseline.")
    else:
        st.info("The simple average did as well or better on this data.")

# ---------- Anomalies ----------
st.subheader("🚨 Unusual Consumption Days")
anomalies = detect_anomalies(df)
if anomalies.empty:
    st.success("No anomalies detected.")
else:
    st.warning(f"{len(anomalies)} unusual day(s) found")
    st.dataframe(anomalies)