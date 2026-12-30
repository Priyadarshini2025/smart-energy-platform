from data_generator import generate_data, DEVICES


def test_row_count():
    df = generate_data(days=2)
    assert len(df) == 2 * 24 * len(DEVICES)


def test_columns():
    df = generate_data(days=1)
    assert list(df.columns) == ["timestamp", "device", "kwh"]


def test_usage_is_positive():
    df = generate_data(days=1)
    assert (df["kwh"] > 0).all()