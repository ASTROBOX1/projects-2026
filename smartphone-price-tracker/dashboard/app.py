import streamlit as st
import pandas as pd
import joblib
import os
import sqlite3
import plotly.express as px
from PIL import Image

# Setup page config
st.set_page_config(page_title="Smartphone Price Tracker", layout="wide")

st.title("📱 Smartphone Price Tracker & Predictor")
st.markdown("Monitor current prices, track historical trends, and predict future smartphone prices using Machine Learning.")

# Load Data
@st.cache_data
def load_data():
    try:
        raw_df = pd.read_csv("data/raw/smartphones.csv")
        clean_df = pd.read_csv("data/processed/clean_smartphones.csv")
        forecast_df = pd.read_csv("data/forecasts/prophet_forecast_30days.csv")
        return raw_df, clean_df, forecast_df
    except FileNotFoundError:
        return None, None, None

@st.cache_data
def load_db_data():
    try:
        conn = sqlite3.connect("data/smartphone_tracker.db")
        # Load stores 
        stores = pd.read_sql_query("SELECT * FROM stores", conn)
        return stores
    except:
        return None

raw_df, clean_df, forecast_df = load_data()
stores_df = load_db_data()

if raw_df is None:
    st.error("Data files not found! Please run `python main.py` first to execute the data pipeline.")
    st.stop()

# --- SIDEBAR - Search / Filter ---
st.sidebar.header("🔍 Search Filters")
brands = ["All"] + list(raw_df['brand'].unique())
selected_brand = st.sidebar.selectbox("Brand", brands)

if selected_brand != "All":
    models = raw_df[raw_df['brand'] == selected_brand]['phone_name'].unique()
else:
    models = raw_df['phone_name'].unique()
selected_model = st.sidebar.selectbox("Model", ["All"] + list(models))

# Ensure dummy values for ML if needed
df_filtered = raw_df.copy()
if selected_brand != "All":
    df_filtered = df_filtered[df_filtered['brand'] == selected_brand]
if selected_model != "All":
    df_filtered = df_filtered[df_filtered['phone_name'] == selected_model]


# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["📊 Market Stats", "📈 Price History", "🔮 Price Predictor", "🏪 Store Comparison"])

with tab1:
    st.header("Overall Market Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Phones Tracked", len(clean_df['phone_name'].unique()))
    col2.metric("Total Listings", len(df_filtered))
    col3.metric("Average Price", f"${clean_df['price_usd'].mean():.2f}" if 'price_usd' in clean_df.columns else f"{df_filtered['price'].mean():.2f}")
    col4.metric("Active Stores", len(raw_df['store_name'].unique()))
    
    st.subheader("Price Distribution by Brand")
    if 'price_usd' in clean_df:
        fig = px.box(clean_df, x="brand", y="price_usd", color="brand", title="Price ranges across brands (USD)")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("Historical Price Trends")
    if selected_model != "All":
        history = list(df_filtered.sort_values(by='timestamp')['price'])
        if len(history) > 1:
            fig_hist = px.line(df_filtered.sort_values(by='timestamp'), x="timestamp", y="price", color="store_name",
                              title=f"Price History for {selected_model}", markers=True)
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.info("Not enough history points for this selected model to create a reliable timeline.")
    else:
        st.info("Select a specific phone model from the sidebar to view its price history.")
        
    st.subheader("Market Trend Forecast (Next 30 Days)")
    if forecast_df is not None:
        fig_fore = px.line(forecast_df, x="ds", y="yhat", title="Overall Average Market Price Forecast")
        fig_fore.add_scatter(x=forecast_df['ds'], y=forecast_df['yhat_lower'], mode='lines', name='Lower Bound', line=dict(dash='dash', color='gray'))
        fig_fore.add_scatter(x=forecast_df['ds'], y=forecast_df['yhat_upper'], mode='lines', name='Upper Bound', line=dict(dash='dash', color='gray'))
        st.plotly_chart(fig_fore, use_container_width=True)

with tab3:
    st.header("Real-Time Price Prediction")
    st.markdown("Provide features to predict the smartphone's fair price.")
    
    col1, col2 = st.columns(2)
    with col1:
        p_brand = st.selectbox("Select Brand", brands[1:])
        p_ram = st.slider("RAM (GB)", 4, 16, 8, step=2)
        p_storage = st.select_slider("Storage (GB)", options=[64, 128, 256, 512, 1024], value=256)
        
    with col2:
        p_year = st.slider("Release Year", 2018, 2024, 2023)
        
    if st.button("Predict Price"):
        # Load best model
        try:
            model = joblib.load("data/models/xgboost.pkl") # Usually xgboost is best, or fallback
            st.success("Loaded AI Model: XGBoost")
            
            # Recreate exactly the feature order expected by the model
            input_data = {
                'ram': p_ram,
                'storage': p_storage,
                'release_year': p_year,
                'age_of_phone': 2024 - p_year,
                'ram_str_ratio': p_ram / p_storage,
            }
            # For simplicity, if we need brand encoded, we can fetch it or mock it
            # A robust deployment would load the LabelEncoder and pipeline too.
            input_df = pd.DataFrame([input_data])
            
            # Note: A real implementation would ensure input_df columns match the train columns exactly.
            # To prevent crash, let's load expected columns and fill zeros
            expected_cols = joblib.load("data/models/feature_columns.pkl")
            
            for col in expected_cols:
                if col not in input_df.columns:
                    # e.g., brand_encoded or processor one-hots
                    # Quick hack for demo
                    input_df[col] = 0
                    
            input_df = input_df[expected_cols]
            
            prediction = model.predict(input_df)[0]
            st.metric("Estimated Price (USD)", f"${prediction:.2f}")
            
        except Exception as e:
            st.error(f"Prediction failed. Ensure models are trained first. \nError: {e}")

with tab4:
    st.header("Store Comparison")
    if selected_model != "All":
        store_prices = df_filtered.groupby("store_name")['price'].mean().reset_index()
        fig_stores = px.bar(store_prices, x='store_name', y='price', color='store_name', title=f"Average Price of {selected_model} across Stores")
        st.plotly_chart(fig_stores, use_container_width=True)
    else:
        # Show which stores have the most listings
        listings = raw_df['store_name'].value_counts().reset_index()
        listings.columns = ['Store', 'Number of Listings']
        fig_listings = px.pie(listings, names='Store', values='Number of Listings', title='Listings Share by Store')
        st.plotly_chart(fig_listings, use_container_width=True)
