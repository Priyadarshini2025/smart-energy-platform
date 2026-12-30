from data_generator import generate_data
from database import save_to_db, load_data, export_csv, import_csv


def test_sqlite_roundtrip(tmp_path):
    db = str(tmp_path / "test.db")
    df = generate_data(days=1)
    save_to_db(df, db)
    loaded = load_data(db)
    assert len(loaded) == len(df)
    assert set(loaded.columns) == {"timestamp", "device", "kwh"}


def test_csv_roundtrip(tmp_path):
    path = str(tmp_path / "data" / "readings.csv")
    df = generate_data(days=1)
    export_csv(df, path)
    assert len(import_csv(path)) == len(df)