# <CST1510 APP>

This is a multi-page Streamlit web app I built for my CST1510 coursework. It brings together three different areas which are AI and Data Science, Cyber Security, and IT Operations, all inside one login protected workspace. Once you sign in, you can browse datasets, filter and update records saved in SQLite, check system or incident statuses, and ask an AI assistant questions about your data.

**Features and Data**

1. AI and Data Science (Dataset Health Console)
   - Looks at global COVID-19 numbers (country, continent, cases, deaths, and population) across 231 countries.
   - Pulls live data from `https://disease.sh/v3/covid-19/countries` using fetch_data.py, cleans it up, and saves it into a SQLite database (`DATA/app.db`) so you can filter, view charts, and add, edit, or delete records.

2. Cyber Security (Incident Console)
   - Reads the Kaggle Global Cybersecurity Threats (2015–2024) CSV from the `DATA/` folder using `app_model/kaggle_loader.py`.
   - Labels each row as normal, suspicious, or active_incident and shows quick summary counts, filters, and a breakdown chart.

3. IT Operations (Ops Console)
   - Uses the Kaggle EC2 Instance Metrics CSV (`system_performance_metrics.csv`) stored in `DATA/`.
   - Checks CPU and memory readings to mark each system as healthy, degraded, or down.

4. Ask AI Assistant
   - It is a separate page available for general questions, it has a drop menu where you can choose between the 3 and ask questions about your dataset.


## Run it

```
python -m pip install -r requirements.txt
python fetch_data.py        # get the data from the API
python load_data.py         # put it in the database
streamlit run main.py       # start the app
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (never upload that file).

## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API |
| `load_data.py` | copies it into the database |
| `main.py`, `pages/` | the Streamlit app |
| `app_model/` | the code: database, users, data, login state, AI |