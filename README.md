# ⚡ Smart Energy Monitoring & Analytics Platform

![CI](https://github.com/Priyadarshini2025/smart-energy-platform/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Docker](https://img.shields.io/badge/docker-ready-2496ED)

🔗 **Live demo:** https://smart-energy-gljxju9fph6txyik6mrnju.streamlit.app

An interactive dashboard that monitors household electricity consumption,
detects abnormal usage with machine learning, forecasts the next 7 days,
and warns when the projected monthly cost exceeds a budget.

![Dashboard](<img width="1920" height="3497" alt="Screenshot 2027-01-01 113815" src="https://github.com/user-attachments/assets/d580108e-9a2b-46a4-9d87-26633caf9fa8" />
)

---

## Features

- **Interactive dashboard** built with Streamlit and Plotly
- **Two storage options:** SQLite database and CSV import/export
- **Anomaly detection** using Isolation Forest to flag unusual consumption days
- **7-day forecast** using a scikit-learn regression model (trend + day-of-week),
  backtested on the last 7 days and reported with MAE and MAPE
- **Baseline comparison:** the model is compared with a simple 7-day average
- **Budget alert:** green, yellow or red status based on projected monthly cost
- **Consumption estimates:** total usage, cost, monthly estimate and peak hour
- **Device filter** to analyse individual appliances
- **Real dataset option:** UCI household power consumption (Jan to Mar 2009)
- **Upload your own CSV** in the format `timestamp, device, kwh`
- **Automated tests** (Pytest), **CI** (GitHub Actions), **Docker** and a **Jenkins** pipeline

---

## Results on the real dataset

Tested on the UCI household dataset (90 days, resampled to hourly):

| Metric | Regression model | Simple 7-day average |
|---|---|---|
| Mean absolute error (MAE) | **2.5 kWh/day** | 6.2 kWh/day |
| Mean absolute % error (MAPE) | 7.7 % | n/a |

The regression model cut the forecast error by more than half compared with
the baseline. Isolation Forest also flagged a three-day drop in usage
(17 to 19 Feb 2009), which is consistent with the household being away.

> On the random simulated data, the simple average often performs as well as
> the model, because random data has no pattern to learn. The dashboard shows
> this comparison honestly.

---

## Architecture

```
data_generator.py ──► database.py ──► analytics.py ──► app.py
 (simulated data)    (SQLite + CSV)   (ML + estimates)  (Streamlit dashboard)
```

---

## Project structure

```
smart-energy-platform/
├── .github/workflows/ci.yml   # GitHub Actions: tests + Docker build
├── sample_data/               # Prepared real dataset (hourly CSV)
├── screenshots/               # Images used in this README
├── tests/                     # Pytest test suite
├── analytics.py               # Anomaly detection, forecast, budget logic
├── app.py                     # Streamlit dashboard
├── data_generator.py          # Simulated smart-meter readings
├── database.py                # SQLite + CSV storage
├── prepare_real_data.py       # Converts the UCI dataset to hourly format
├── Dockerfile                 # Container image
├── Jenkinsfile                # Jenkins CI/CD pipeline
├── pytest.ini                 # Pytest configuration
└── requirements.txt           # Python dependencies
```

---

## Run locally

Requires Python 3.12 or newer and Git.

```bash
git clone https://github.com/Priyadarshini2025/smart-energy-platform.git
cd smart-energy-platform

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux

pip install -r requirements.txt
python database.py             # creates the SQLite database and a CSV copy
streamlit run app.py
```

Open http://localhost:8501.

### Using the real dataset

1. Download *Individual household electric power consumption* from the
   [UCI Machine Learning Repository](https://archive.ics.uci.edu/).
2. Place `household_power_consumption.txt` in the project folder.
3. Run `python prepare_real_data.py`.
4. Tick **Use real dataset (UCI household)** in the dashboard sidebar.

### Using your own CSV

Upload a file with these columns:

```
timestamp,device,kwh
2026-01-01 00:00:00,Air Conditioner,1.2
```

---

## Run the tests

```bash
pytest -v
```

The tests cover data generation, SQLite and CSV storage, anomaly detection,
cost and consumption estimates, the regression forecast and the budget alert.

---

## Run with Docker

```bash
docker build -t smart-energy-platform .
docker run -p 8501:8501 smart-energy-platform
```

Open http://localhost:8501.

---

## CI/CD

### GitHub Actions

On every push, the workflow in `.github/workflows/ci.yml`:
1. installs dependencies,
2. runs the Pytest suite,
3. builds the Docker image.

![GitHub Actions](<img width="1908" height="902" alt="Screenshot 2027-01-01 114804" src="https://github.com/user-attachments/assets/ce7d9f02-7bd0-40fa-9a60-88fb112f13f0" />
)

### Jenkins

The `Jenkinsfile` defines a pipeline with four stages:
**Checkout → Install Dependencies → Run Tests → Build Docker Image**.

![Jenkins pipeline](<img width="1920" height="1080" alt="Screenshot 2027-01-01 112642" src="https://github.com/user-attachments/assets/a04861c7-19ea-4554-873e-f95e99032d5c" />
)

---

## Deployment

The app is deployed on **Streamlit Community Cloud** (free). It creates its
own SQLite database on first load, so no extra setup is needed.

---

## Data sources

- **Simulated data:** generated by `data_generator.py` for five appliances
  (air conditioner, refrigerator, washing machine, lighting, television) with
  evening peaks and lower night-time usage.
- **Real data (optional):** UCI *Individual household electric power
  consumption* dataset, Jan to Mar 2009, resampled from per-minute to hourly.
  Source: UCI Machine Learning Repository.

The cost estimate uses a fixed rate of ₹8 per kWh, which you can change in
`analytics.py` (`COST_PER_KWH`). The UCI data comes from a French household,
so the ₹ cost on that data is for demonstration only.

---

## Limitations

- Default data is simulated, not from real smart meters
- Forecasting uses a linear regression on daily totals, not a deep model
- Data is loaded in batches, not streamed in real time
- No user login

## Future improvements

- Live data ingestion from smart meters (MQTT or an API)
- Stronger forecasting models (Prophet, gradient boosting)
- PostgreSQL instead of SQLite
- User accounts and per-household budgets
- Email or SMS alerts for anomalies and budget limits

---

## Tech stack

Python · Pandas · scikit-learn · Streamlit · Plotly · SQLite · Pytest ·
Docker · GitHub Actions · Jenkins

---

## Author

**Priyadarshini Satapathy**
GitHub: [@Priyadarshini2025](https://github.com/Priyadarshini2025)
