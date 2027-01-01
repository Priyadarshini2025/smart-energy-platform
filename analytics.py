import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error

COST_PER_KWH = 8  # change to your local rate (₹ per unit)


# ---------- Basic helpers ----------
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


# ---------- Anomaly detection ----------
def detect_anomalies(df):
    """Finds unusual days using machine learning (Isolation Forest)."""
    daily = daily_usage(df)
    model = IsolationForest(contamination=0.05, random_state=42)
    daily["anomaly"] = model.fit_predict(daily[["kwh"]])
    return daily[daily["anomaly"] == -1]


# ---------- Simple estimates ----------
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


# ---------- Regression forecast (Part A) ----------
def _features(dates, start):
    """Trend (days since start) + day-of-week one-hot columns."""
    dates = pd.Series(pd.to_datetime(dates))
    X = pd.DataFrame({"trend": (dates - start).dt.days.values})
    for d in range(7):
        X[f"dow_{d}"] = (dates.dt.dayofweek.values == d).astype(int)
    return X


def forecast_next_week(df, horizon=7, test_days=7):
    """Regression forecast + backtest error. Returns None if too little data."""
    daily = daily_usage(df)
    daily["date"] = pd.to_datetime(daily["date"])
    if len(daily) < test_days + 14:
        return None

    start = daily["date"].min()
    X = _features(daily["date"], start)
    y = daily["kwh"].values

    # Backtest: train without the last `test_days`, then predict them
    model = LinearRegression().fit(X[:-test_days], y[:-test_days])
    pred = model.predict(X[-test_days:])
    actual = y[-test_days:]
    mae = mean_absolute_error(actual, pred)
    mape = mean_absolute_percentage_error(actual, pred) * 100

    # Baseline: the old "average of last 7 days" method, same test window
    baseline = y[:-test_days][-7:].mean()
    baseline_mae = mean_absolute_error(actual, np.full(test_days, baseline))

    # Final model trained on all data, used for the real forecast
    model = LinearRegression().fit(X, y)
    future_dates = pd.date_range(daily["date"].max() + pd.Timedelta(days=1),
                                 periods=horizon)
    future = pd.DataFrame({
        "date": future_dates,
        "kwh": model.predict(_features(future_dates, start)),
    })
    return {"forecast": future, "mae": mae, "mape": mape,
            "baseline_mae": baseline_mae}


# ---------- Budget alert (Part B) ----------
def budget_status(df, budget):
    """Compare the projected monthly cost with a budget (in ₹)."""
    projected = estimate_monthly_consumption(df) * COST_PER_KWH
    percent = projected / budget * 100 if budget > 0 else 0.0
    if percent >= 100:
        level = "over"
    elif percent >= 80:
        level = "warning"
    else:
        level = "ok"
    return {"projected_cost": projected, "percent": percent, "level": level}