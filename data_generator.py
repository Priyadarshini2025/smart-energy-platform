import random
from datetime import datetime, timedelta
import pandas as pd

DEVICES = {
    "Air Conditioner": (1.0, 2.5),
    "Refrigerator": (0.1, 0.3),
    "Washing Machine": (0.2, 1.0),
    "Lighting": (0.05, 0.4),
    "Television": (0.1, 0.3),
}

def generate_data(days=30):
    rows = []
    start = datetime.now() - timedelta(days=days)
    for h in range(days * 24):
        ts = start + timedelta(hours=h)
        for device, (low, high) in DEVICES.items():
            usage = random.uniform(low, high)
            # Evening peak: more usage 6pm-10pm
            if 18 <= ts.hour <= 22:
                usage *= 1.5
            # Night: less usage
            if 0 <= ts.hour <= 5:
                usage *= 0.4
            rows.append({
                "timestamp": ts,
                "device": device,
                "kwh": round(usage, 3),
            })
    return pd.DataFrame(rows)