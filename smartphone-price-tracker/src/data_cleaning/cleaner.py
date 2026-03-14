import pandas as pd
import numpy as np

def clean_data(input_csv="data/raw/smartphones.csv", output_csv="data/processed/clean_smartphones.csv"):
    print(f"Loading raw data from {input_csv}...")
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return None

    # 1. Handle Missing Values
    print("Checking missing values...")
    # Let's say RAM missing values can be imputed with median for that brand/model
    if 'ram' in df.columns:
        df['ram'] = df.groupby('brand')['ram'].transform(lambda x: x.fillna(x.median()))
        df['ram'] = df['ram'].fillna(8) # fallback

    # 2. Remove Duplicates
    initial_rows = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {initial_rows - len(df)} duplicate rows.")

    # 3. Convert prices to one currency
    # Assuming standard AED for Middle East, conversion to USD if AED is seen.
    # Let's keep it in AED but provide a USD column
    if 'currency' in df.columns and 'price' in df.columns:
        df['price_usd'] = np.where(df['currency'] == 'AED', df['price'] / 3.67, df['price'])
        
    # 4. Detect and remove outliers for price
    # Simple IQR based outlier detection per brand
    def remove_brand_outliers(group):
        Q1 = group['price'].quantile(0.25)
        Q3 = group['price'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return group[(group['price'] >= lower_bound) & (group['price'] <= upper_bound)]
    
    initial_rows = len(df)
    df = df.groupby('brand', group_keys=False).apply(remove_brand_outliers)
    print(f"Dropped {initial_rows - len(df)} outlier price rows.")

    # Save cleaned data
    df.to_csv(output_csv, index=False)
    print(f"Cleaned data saved to {output_csv}")
    return df

if __name__ == "__main__":
    clean_data()
