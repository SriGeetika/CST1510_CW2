import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.kaggle_loader import find_column, load_csv
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:  # no secrets file, or no such key
        return None


def get_cyber_status(value):
    """Classify a cyber incident row based on its loss or severity number."""
    if value >= 50:
        return "active_incident"
    if value >= 10:
        return "suspicious"
    return "normal"


def get_it_health(cpu, memory):
    """Classify an IT server reading as healthy, degraded, or down."""
    if cpu > 90 or memory > 90:
        return "down"
    if cpu >= 70 or memory >= 75:
        return "degraded"
    return "healthy"


def load_division_df(division):
    """Return the DataFrame for the selected division."""
    if division == "AI and Data Science":
        conn = connect_database()
        df = get_all_records(conn)
        conn.close()
        return df, "The database is empty. Run `python load_data.py` first."

    if division == "Cyber Security":
        df = load_csv(r"C:\Users\kgeet\OneDrive\Geetika\CST1510_CW2\DATA\Global_Cybersecurity_Threats_2015-2024.csv")
        if df.empty:
            return df, "Put your Kaggle CSV at `DATA/cyber_threats.csv` first."
        loss_col = find_column(df, ["loss", "severity", "impact"])
        statuses = []
        for i in range(len(df)):
            val = 0
            if loss_col is not None:
                try:
                    val = float(df.iloc[i][loss_col])
                except (ValueError, TypeError):
                    val = 0
            statuses.append(get_cyber_status(val))
        df["status"] = statuses
        return df, ""

    # IT
    df = load_csv(r"C:\Users\kgeet\OneDrive\Geetika\CST1510_CW2\DATA\system_performance_metrics.csv")
    if df.empty:
        return df, "Put your Kaggle CSV at `DATA/system_performance_metrics.csv` first."
    cpu_col = find_column(df, ["cpu"])
    mem_col = find_column(df, ["memory", "mem", "ram"])
    health_list = []
    for i in range(len(df)):
        cpu = 0
        mem = 0
        if cpu_col is not None:
            try:
                cpu = float(df.iloc[i][cpu_col])
            except (ValueError, TypeError):
                cpu = 0
        if mem_col is not None:
            try:
                mem = float(df.iloc[i][mem_col])
            except (ValueError, TypeError):
                mem = 0
        health_list.append(get_it_health(cpu, mem))
    df["health"] = health_list
    return df, ""


st.title("Ask AI about your data")
st.write("Welcome to your AI assistant! Ask questions to help understand your data better.")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

division = st.selectbox(
    "Division",
    ["AI and Data Science", "Cyber Security", "IT"],
)

df, empty_message = load_division_df(division)
if df.empty:
    st.info(empty_message)
    st.stop()

chat_key = f"chat_{division}"
if chat_key not in st.session_state:
    st.session_state[chat_key] = []

for message in st.session_state[chat_key]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input(f"Ask a question about {division} data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        prompt_with_division = f"[{division}] {question}"
        answer = ask_ai(prompt_with_division, df, api_key, st.session_state[chat_key])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state[chat_key] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

if st.session_state[chat_key] and st.button("Clear chat"):
    st.session_state[chat_key] = []
    st.rerun()