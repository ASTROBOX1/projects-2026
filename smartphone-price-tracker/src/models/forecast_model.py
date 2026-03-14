import pandas as pd
from prophet import Prophet
import os

def generate_forecast(input_csv="data/raw/smartphones.csv", output_dir="data/forecasts", periods=30):
    """
    Generate price forecasts using Prophet. 
    Here we forecast the overall average price of smartphones over time.
    """
    print(f"Loading raw data for forecasting from {input_csv}...")
    try:
        # We use raw data because it contains timestamps
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return None

    if 'timestamp' not in df.columns or 'price' not in df.columns:
        print("Required columns (timestamp, price) missing for forecasting.")
        return
        
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    
    # Aggregate average price by date for overall market trend
    daily_avg = df.groupby('date')['price'].mean().reset_index()
    daily_avg.columns = ['ds', 'y']
    
    print("Training Prophet model on daily average prices...")
    
    model = Prophet(yearly_seasonality=False, weekly_seasonality=True, daily_seasonality=False)
    model.fit(daily_avg)
    
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Save forecast data
    forecast_df = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
    output_file = f"{output_dir}/prophet_forecast_{periods}days.csv"
    forecast_df.to_csv(output_file, index=False)
    
    # Plot forecast and save
    fig1 = model.plot(forecast)
    fig1.savefig(f"{output_dir}/prophet_forecast_plot.png")
    
    print(f"Forecasting complete. Plot and data saved to {output_dir}")
    return forecast_df

if __name__ == "__main__":
    generate_forecast()
