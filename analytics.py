import pandas as pd
from sklearn.ensemble import IsolationForest

COST_PER_KWH = 8  # change to your local rate (₹ per unit)


def add_time_columns(df):
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    return df


def daily_usage(df):
    return df.groupby("date")["kwh"].sum().reset_index()


def usage_by_device(df):
    return df.groupby("device")["kwh"].sum().reset_index()


def hourly_pattern(df):
    return df.groupby("hour")["kwh"].mean().reset_index()


def total_cost(df):
    return df["kwh"].sum() * COST_PER_KWH


def detect_anomalies(df):
    """Finds unusual days using machine learning (Isolation Forest)."""
    daily = daily_usage(df)
    model = IsolationForest(contamination=0.05, random_state=42)
    daily["anomaly"] = model.fit_predict(daily[["kwh"]])
    return daily[daily["anomaly"] == -1]


def predict_next_week(df):
    """Simple forecast: average of last 7 days x 7."""
    daily = daily_usage(df)
    return daily["kwh"].tail(7).mean() * 7


def estimate_monthly_consumption(df):
    """Consumption estimation: average daily usage x 30."""
    return daily_usage(df)["kwh"].mean() * 30


def peak_hour(df):
    hourly = hourly_pattern(df)
    return int(hourly.loc[hourly["kwh"].idxmax(), "hour"])