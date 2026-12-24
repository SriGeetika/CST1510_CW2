import streamlit as st
from app_model.db import connect_database
from app_model.kaggle_loader import find_column, load_csv
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Data Insights Dashboard")


def get_cyber_status(value):
    """Classify a cyber incident based on financial loss or severity."""
    if value >= 50:
        return "active_incident"
    elif value >= 10:
        return "suspicious"
    else:
        return "normal"


def get_it_health(cpu, memory):
    """Classify an IT server reading as healthy, degraded, or down."""
    if cpu > 90 or memory > 90:
        return "down"
    elif cpu >= 70 or memory >= 75:
        return "degraded"
    else:
        return "healthy"


# Dropdown menu to switch between the 3 divisions
division = st.selectbox(
    "Choose a Division",
    ["AI and Data Science (COVID-19)", "Cyber Security", "IT"],
)

# 1. COVID-19 Dashboard (reads from SQLite)
if division == "AI and Data Science (COVID-19)":
    conn = connect_database()
    df = get_all_records(conn)
    conn.close()

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")
        st.stop()

    text_columns = list(df.select_dtypes(exclude="number").columns)
    number_columns = []
    for col in df.select_dtypes("number").columns:
        if col != "row_id":
            number_columns.append(col)

    category = st.sidebar.selectbox("Group by (text column)", text_columns)
    value = st.sidebar.selectbox("Measure (number column)", number_columns)

    choices = sorted(df[category].dropna().unique())
    chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
    df = df[df[category].isin(chosen)]
    df = df.dropna(subset=[value])

    if df.empty:
        st.warning("No rows match these filters.")
        st.stop()

    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", len(df))
    c2.metric(f"Average {value}", round(df[value].mean(), 2))
    c3.metric(f"Highest {value}", df[value].max())

    left, right = st.columns(2)
    left.subheader(f"Rows per {category}")
    left.bar_chart(df[category].value_counts())

    right.subheader(f"Average {value} per {category}")
    right.bar_chart(df.groupby(category)[value].mean())

    st.subheader(f"Every row: {value}")
    st.line_chart(df[value].reset_index(drop=True))

    if "deaths" in df.columns:
        average_deaths = df.groupby(category)["deaths"].mean()
        sorted_deaths = average_deaths.sort_values(ascending=False)
        top_category = sorted_deaths.index[0]
        top_average = sorted_deaths.iloc[0]

        st.subheader(f"Category with the highest average deaths: {top_category}")
        st.metric("Highest Average Deaths", round(top_average, 2))
        st.bar_chart(average_deaths)

# 2. Cyber Security Console (reads from CSV)
elif division == "Cyber Security":
    df = load_csv(r"C:\Users\kgeet\OneDrive\Geetika\CST1510_CW2\DATA\Global_Cybersecurity_Threats_2015-2024.csv")

    if df.empty:
        st.info("Put your CSV file at `DATA/Global_Cybersecurity_Threats_2015-2024.csv`.")
        st.stop()

    loss_col = find_column(df, ["loss", "severity", "impact"])
    type_col = find_column(df, ["attack", "threat", "type"])

    statuses = []
    for i in range(len(df)):
        number = 0
        if loss_col is not None:
            raw_value = df.iloc[i][loss_col]
            try:
                number = float(raw_value)
            except (ValueError, TypeError):
                number = 0
        statuses.append(get_cyber_status(number))

    df["status"] = statuses

    choice = st.selectbox("Filter status", ["all", "normal", "suspicious", "active_incident"])
    if choice == "all":
        view = df
    else:
        view = df[df["status"] == choice]

    col1, col2, col3 = st.columns(3)
    col1.metric("Active Incidents", int((df["status"] == "active_incident").sum()))
    col2.metric("Suspicious", int((df["status"] == "suspicious").sum()))
    col3.metric("Normal", int((df["status"] == "normal").sum()))

    if type_col is not None and not view.empty:
        st.subheader("Top Attack Types")
        st.bar_chart(view[type_col].value_counts().head(8))

    st.dataframe(view, use_container_width=True)

# 3. IT Ops Console (reads from CSV)
else:
    df = load_csv(r"C:\Users\kgeet\OneDrive\Geetika\CST1510_CW2\DATA\system_performance_metrics.csv")

    if df.empty:
        st.info("Put your CSV file at `DATA/system_performance_metrics.csv`.")
        st.stop()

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

    choice = st.selectbox("Filter health", ["all", "healthy", "degraded", "down"])
    if choice == "all":
        view = df
    else:
        view = df[df["health"] == choice]

    col1, col2, col3 = st.columns(3)
    col1.metric("Healthy", int((df["health"] == "healthy").sum()))
    col2.metric("Degraded", int((df["health"] == "degraded").sum()))
    col3.metric("Down", int((df["health"] == "down").sum()))

    if cpu_col is not None and not view.empty:
        st.subheader("CPU Usage Across Readings")
        st.line_chart(view[cpu_col].reset_index(drop=True))

    st.dataframe(view, use_container_width=True)