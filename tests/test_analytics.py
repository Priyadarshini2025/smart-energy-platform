import pandas as pd
import pytest
from analytics import (
    add_time_columns, daily_usage, total_cost, detect_anomalies,
    estimate_monthly_consumption, predict_next_week, peak_hour, COST_PER_KWH,
)


def make_df(spike=False):
    """30 days with 10 kWh per day (optionally one huge spike on day 15)."""
    rows = []
    for d in range(30):
        rows.append({
            "timestamp": pd.Timestamp("2026-01-01") + pd.Timedelta(days=d),
            "device": "AC",
            "kwh": 200.0 if (spike and d == 15) else 10.0,
        })
    return add_time_columns(pd.DataFrame(rows))


def test_total_cost():
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01"] * 4),
        "device": ["AC"] * 4,
        "kwh": [2.5] * 4,
    })
    assert total_cost(df) == pytest.approx(10 * COST_PER_KWH)


def test_daily_usage():
    daily = daily_usage(make_df())
    assert len(daily) == 30
    assert daily["kwh"].iloc[0] == pytest.approx(10.0)


def test_detects_spike():
    anomalies = detect_anomalies(make_df(spike=True))
    assert len(anomalies) >= 1
    assert 200.0 in anomalies["kwh"].values


def test_monthly_estimate():
    assert estimate_monthly_consumption(make_df()) == pytest.approx(300.0)


def test_weekly_forecast():
    assert predict_next_week(make_df()) == pytest.approx(70.0)


def test_peak_hour():
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(["2026-01-01 03:00", "2026-01-01 19:00"]),
        "device": ["AC", "AC"],
        "kwh": [1.0, 5.0],
    })
    assert peak_hour(add_time_columns(df)) == 19