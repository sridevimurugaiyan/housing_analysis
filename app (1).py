
import streamlit as st
import pandas as pd
import numpy as np

# Page setup
st.set_page_config(page_title="FDS Dashboard", layout="wide")

# Load dataset
df = pd.read_csv("fds.csv")

# Convert date
df['date'] = pd.to_datetime(df['date'])

# ------------------ DATA CLEANING (FROM YOUR PDF) ------------------
for col in df.columns:
    if df[col].dtype == 'object':
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].mode()[0])
    else:
        df[col] = df[col].fillna(df[col].mean())

# Remove duplicates
df.drop_duplicates(inplace=True)

# Create new column
df['price_per_unit_area'] = df['average_price'] / df['houses_sold']

# Standardize area
df['area'] = df['area'].str.lower().str.strip()

# ------------------ TITLE ------------------
st.title("🏠 House Price Analysis Dashboard")

# ------------------ SIDEBAR FILTER ------------------
st.sidebar.header("Filters")

area = st.sidebar.selectbox("Select Area", df['area'].unique())

date_range = st.sidebar.date_input(
    "Select Date Range",
    [df['date'].min(), df['date'].max()]
)

# Filter data
filtered = df[
    (df['area'] == area) &
    (df['date'] >= pd.to_datetime(date_range[0])) &
    (df['date'] <= pd.to_datetime(date_range[1]))
]

# ------------------ KPI ------------------
col1, col2, col3 = st.columns(3)

col1.metric("Average Price", int(filtered['average_price'].mean()))
col2.metric("Total Houses Sold", int(filtered['houses_sold'].sum()))
col3.metric("Avg Crimes", int(filtered['no_of_crimes'].mean()))

# ------------------ CHARTS ------------------
st.subheader("📈 Price Trend")
st.line_chart(filtered.set_index('date')['average_price'])

st.subheader("🏘 Houses Sold")
st.bar_chart(filtered.set_index('date')['houses_sold'])

# ------------------ ANALYSIS (FROM YOUR PDF) ------------------

# Average price by location
st.subheader("📊 Average Price by Area")
area_avg = df.groupby('area')['average_price'].mean().sort_values(ascending=False)
st.bar_chart(area_avg)

# Top 5 expensive houses
st.subheader("💰 Top 5 Expensive Houses")
st.dataframe(df.nlargest(5, 'average_price'))

# Price comparison
st.subheader("📉 Price Comparison (Min, Max, Mean)")
price_stats = df.groupby('area')['average_price'].agg(['min','max','mean'])
st.dataframe(price_stats)

# Correlation
st.subheader("🔗 Correlation (Houses Sold vs Price)")
corr = df['houses_sold'].corr(df['average_price'])
st.write("Correlation:", corr)

# Outliers
st.subheader("⚠️ Outliers in Price")
Q1 = df['average_price'].quantile(0.25)
Q3 = df['average_price'].quantile(0.75)
IQR = Q3 - Q1

outliers = df[(df['average_price'] < Q1 - 1.5*IQR) | (df['average_price'] > Q3 + 1.5*IQR)]
st.dataframe(outliers)

# ------------------ DATA VIEW ------------------
st.subheader("📄 Dataset Preview")
st.dataframe(filtered)
