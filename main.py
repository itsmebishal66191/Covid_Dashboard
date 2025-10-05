import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="COVID-19 Dashboard", layout="wide")
st.title("📊 COVID-19 Dashboard (COVID-19 Data)")

# -----------------------
# Cache files
# -----------------------
CASE_FILE = "covid_cases.csv"
VAX_FILE = "covid_vax.csv"

# -----------------------
# Load cases dataset
# -----------------------
@st.cache_data
def load_cases(force_refresh=False):
    if not force_refresh and os.path.exists(CASE_FILE):
        df = pd.read_csv(CASE_FILE, on_bad_lines="skip")
    else:
        url = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/jhu/total_cases.csv"
        df = pd.read_csv(url, on_bad_lines="skip")
        df.to_csv(CASE_FILE, index=False)
    df.columns = df.columns.str.strip()
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    return df

# -----------------------
# Load vaccination dataset
# -----------------------
@st.cache_data
def load_vax(force_refresh=False):
    if not force_refresh and os.path.exists(VAX_FILE):
        df = pd.read_csv(VAX_FILE, on_bad_lines="skip")
    else:
        url = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/vaccinations/vaccinations.csv"
        df = pd.read_csv(url, on_bad_lines="skip")
        df.to_csv(VAX_FILE, index=False)
    df.columns = df.columns.str.strip()
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    return df

# -----------------------
# Load data
# -----------------------
cases_df = load_cases()
vax_df = load_vax()

# -----------------------
# Sidebar filters
# -----------------------
countries = sorted([c for c in cases_df.columns if c != 'date'])
selected_country = st.sidebar.selectbox("Select Country", countries)

min_date = cases_df['date'].min()
max_date = cases_df['date'].max()
date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

# -----------------------
# Filter country data
# -----------------------
country_df = cases_df[['date', selected_country]].copy()
country_df.rename(columns={selected_country: 'Cumulative_cases'}, inplace=True)
country_df['New_cases'] = country_df['Cumulative_cases'].diff().fillna(0)
country_df = country_df[(country_df['date'] >= pd.to_datetime(date_range[0])) &
                        (country_df['date'] <= pd.to_datetime(date_range[1]))]

# -----------------------
# Vaccination data
# -----------------------
vax_country = vax_df[vax_df['location'] == selected_country]
if not vax_country.empty:
    latest_vax = vax_country.sort_values('date').iloc[-1]
    people_vaccinated = int(latest_vax.get('people_vaccinated', 0))
    people_fully_vaccinated = int(latest_vax.get('people_fully_vaccinated', 0))
else:
    people_vaccinated = 0
    people_fully_vaccinated = 0

# -----------------------
# KPIs
# -----------------------
latest = country_df.iloc[-1]
st.subheader(f"📌 Latest Situation in {selected_country}")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Cases", f"{int(latest['Cumulative_cases']):,}")
col2.metric("Total Deaths", "N/A")  # deaths not in this CSV
col3.metric("New Cases (latest day)", f"{int(latest['New_cases']):,}")
col4.metric("People Vaccinated", f"{people_vaccinated:,}")
col5.metric("Fully Vaccinated", f"{people_fully_vaccinated:,}")

# -----------------------
# Charts
# -----------------------
st.subheader(f"📈 Trend of COVID-19 in {selected_country}")
tab1, tab2 = st.tabs(["Daily Cases", "Cumulative Trend"])

with tab1:
    st.line_chart(country_df.set_index("date")["New_cases"])

with tab2:
    st.line_chart(country_df.set_index("date")["Cumulative_cases"])

# -----------------------
# Recent Data Table
# -----------------------
st.subheader(f"🗂️ Recent Data ({selected_country})")
st.dataframe(country_df.tail(20))
