# Smartphone Price Tracker & Price Prediction System

An end-to-end Data Science project built using Python. This system collects (or generates) smartphone price data, stores it in a database, performs exploratory analysis, trains machine learning models to predict prices, forecasts future trends, and presents it all in an interactive dashboard.

## Project Structure
`data/` - Contains raw and processed CSV files.
`notebooks/` - For Jupyter notebooks (if any).
`src/` - Core Python modules organized by pipeline step.
`database/` - Database connection and schema setup.
`dashboard/` - Streamlit application files.

## Setup Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the pipeline (Data Gen, DB setup, Clean, Train, etc.):**
   ```bash
   python main.py
   ```

3. **Run the Dashboard:**
   ```bash
   streamlit run dashboard/app.py
   ```
