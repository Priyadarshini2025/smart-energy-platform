import os
import pandas as pd

SRC = "household_power_consumption.txt"
OUT = "sample_data/real_readings.csv"

df = pd.read_csv(SRC, sep=";", na_values=["?"], low_memory=False)
df["timestamp"] = pd.to_datetime(
    df["Date"] + " " + df["Time"], format="%d/%m/%Y %H:%M:%S"
)
df = df.drop(columns=["Date", "Time"]).dropna()

# Keep Jan-Mar 2009 (about 90 days)
df = df[(df["timestamp"] >= "2009-01-01") & (df["timestamp"] < "2009-04-01")]

# Global_active_power is in kW (per-minute average); sub-meters are in Wh
total_wh = df["Global_active_power"] * 1000 / 60
df["Kitchen"] = df["Sub_metering_1"]
df["Laundry"] = df["Sub_metering_2"]
df["Water Heater & AC"] = df["Sub_metering_3"]
df["Other"] = (total_wh - df["Sub_metering_1"] - df["Sub_metering_2"]
               - df["Sub_metering_3"]).clip(lower=0)

cols = ["Kitchen", "Laundry", "Water Heater & AC", "Other"]
hourly = df.set_index("timestamp")[cols].resample("h").sum() / 1000  # Wh -> kWh

long = hourly.reset_index().melt(
    id_vars="timestamp", var_name="device", value_name="kwh"
)
long["kwh"] = long["kwh"].round(3)

os.makedirs("sample_data", exist_ok=True)
long.to_csv(OUT, index=False)
print("Saved", len(long), "rows to", OUT)