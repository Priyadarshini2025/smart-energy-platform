import os
import sqlite3
import pandas as pd
from data_generator import generate_data

DB_NAME = "energy.db"
CSV_PATH = "data/readings.csv"


def save_to_db(df, db_name=DB_NAME):
    conn = sqlite3.connect(db_name)
    df.to_sql("readings", conn, if_exists="replace", index=False)
    conn.close()


def load_data(db_name=DB_NAME):
    conn = sqlite3.connect(db_name)
    df = pd.read_sql("SELECT * FROM readings", conn, parse_dates=["timestamp"])
    conn.close()
    return df


def export_csv(df, path=CSV_PATH):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    df.to_csv(path, index=False)


def import_csv(path):
    return pd.read_csv(path, parse_dates=["timestamp"])


def create_database(days=30, db_name=DB_NAME):
    """Generate data, store it in SQLite AND save a CSV copy."""
    df = generate_data(days=days)
    save_to_db(df, db_name)
    export_csv(df)
    print("Database created with", len(df), "readings")
    return df


if __name__ == "__main__":
    create_database()