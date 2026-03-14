import pandas as pd
from sklearn.preprocessing import LabelEncoder
import os

def engineer_features(input_csv="data/processed/clean_smartphones.csv", output_csv="data/processed/featured_smartphones.csv"):
    print(f"Loading cleaned data for Feature Engineering from {input_csv}...")
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return None

    # 1. Price per GB Storage
    df['price_per_gb'] = df['price_usd'] / df['storage']

    # 2. Age of Phone
    current_year = 2024 # We're using 2024 as our base simulated year context roughly
    df['age_of_phone'] = current_year - df['release_year']

    # 3. RAM to Storage Ratio
    df['ram_str_ratio'] = df['ram'] / df['storage']

    # 4. Brand Encoded (Label Encoding)
    le = LabelEncoder()
    df['brand_encoded'] = le.fit_transform(df['brand'])

    # Save LabelEncoder mapping for later use (or just remember it)
    brand_mapping = dict(zip(le.classes_, le.transform(le.classes_)))
    print("Brand encoding mapping:", brand_mapping)

    # Convert processor to somewhat continuous or one-hot? We'll drop complex strings for simple ML models 
    # Or keep it one-hot. Let's do One-Hot for processor to learn its value.
    df = pd.get_dummies(df, columns=['processor'], drop_first=True)
    
    # We might want to keep the unencoded strings for the dashboard, so let's keep them,
    # except the get_dummies removed processor. Let's just create processor dummies but keep original.
    
    # Saving engineering result
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    df.to_csv(output_csv, index=False)
    print(f"Feature engineering complete. Data saved to {output_csv}")
    
    return df

if __name__ == "__main__":
    engineer_features()
