import os
import argparse
from src.data_collection.scraper import SmartphoneScraper
from src.data_collection.sample_generator import generate_sample_data
from database.db_setup import setup_db, ingest_data
from src.data_cleaning.cleaner import clean_data
from src.utils.eda import generate_eda
from src.feature_engineering.engineer import engineer_features
from src.models.train_model import train_and_evaluate
from src.models.forecast_model import generate_forecast

def main():
    parser = argparse.ArgumentParser(description="Smartphone Price Tracker Pipeline")
    parser.add_argument("--step", type=str, help="Which step to run (scrape, generate_sample, build_db, clean, eda, feature, train, forecast, all)", default="all")
    args = parser.parse_args()
    
    # Ensure directories exist
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    
    if args.step in ["generate_sample", "all"]:
        print("\n--- 1. Generating Sample Data ---")
        generate_sample_data("data/raw/smartphones.csv")
    
    if args.step in ["scrape", "all"] and args.step != "all":
        print("\n--- 1b. Scraping Data ---")
        scraper = SmartphoneScraper()
        scraper.scrape_dummy_site("data/raw/smartphones.csv")

    if args.step in ["build_db", "all"]:
        print("\n--- 2. Database Setup & Ingestion ---")
        setup_db()
        ingest_data("data/raw/smartphones.csv")

    if args.step in ["clean", "all"]:
        print("\n--- 3. Data Cleaning ---")
        clean_data("data/raw/smartphones.csv", "data/processed/clean_smartphones.csv")

    if args.step in ["eda", "all"]:
        print("\n--- 4. Exploratory Data Analysis ---")
        generate_eda("data/processed/clean_smartphones.csv", "data/eda_plots")

    if args.step in ["feature", "all"]:
        print("\n--- 5. Feature Engineering ---")
        engineer_features("data/processed/clean_smartphones.csv", "data/processed/featured_smartphones.csv")

    if args.step in ["train", "all"]:
        print("\n--- 6. Model Training ---")
        train_and_evaluate("data/processed/featured_smartphones.csv", "data/models")

    if args.step in ["forecast", "all"]:
        print("\n--- 7. Price Forecasting ---")
        generate_forecast("data/raw/smartphones.csv", "data/forecasts", periods=30)
        
    print("\n>>> Pipeline execution completed! <<<")
    print("To view insights, run: streamlit run dashboard/app.py")

if __name__ == "__main__":
    main()

