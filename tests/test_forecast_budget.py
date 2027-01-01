import pandas as pd
from analytics import (
    add_time_columns, forecast_next_week, budget_status, COST_PER_KWH,
)


def make_df(days=42):
    """Usage with a clean weekly pattern: 10 + (day number mod 7)."""
    rows = [{
        "timestamp": pd.Timestamp("2026-01-01") + pd.Timedelta(days=d),
        "device": "AC",
        "kwh": 10.0 + (d % 7),
    } for d in range(days)]
    return add_time_columns(pd.DataFrame(rows))


def test_forecast_length_and_error():
    result = forecast_next_week(make_df())
    assert len(result["forecast"]) == 7
    assert result["mae"] < 0.1
    assert (result["forecast"]["kwh"] > 0).all()


def test_forecast_needs_enough_data():
    assert forecast_next_week(make_df(days=10)) is None


def test_budget_levels():
    df = make_df()  # average about 13 kWh/day
    projected = budget_status(df, 1)["projected_cost"]
    assert projected > 0
    assert budget_status(df, projected * 2)["level"] == "ok"
    assert budget_status(df, projected * 1.1)["level"] == "warning"
    assert budget_status(df, projected * 0.5)["level"] == "over"