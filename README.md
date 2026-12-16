# <CST1510 APP>

This is an interactive Streamlit web application for exploring, visualizing and managing global COVID-19 statistics across 231 countries. Its built for students, researchers and data analysts who want to filter country-level metrics, update records in a SQLite database and query dataset summaries using an AI assisstant.

**Data:** Global COVID-19 country statistics (cases, deaths, and population by country and continent), fetched via fetch_data.py from https://disease.sh/v3/covid-19/countries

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