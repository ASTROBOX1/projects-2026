import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def train_and_evaluate(input_csv="data/processed/featured_smartphones.csv", model_dir="data/models"):
    print(f"Loading engineered data from {input_csv} for training...")
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return None

    # Let's select features (using original for simplicity, plus brand_encoded)
    # We will use brand_encoded, ram, storage, release_year as base features.
    
    # Let's drop columns we don't need for ML or would leak data
    drop_cols = ['phone_name', 'brand', 'currency', 'store_name', 'country', 'timestamp', 'price', 'processor']
    
    # Wait, in the engineer step we made dummies for processor.
    # Let's just grab numeric columns except IDs or non-features
    numeric_df = df.select_dtypes(include=[np.number])
    if 'price' in numeric_df.columns:
        numeric_df = numeric_df.drop('price', axis=1) # Target is price_usd
    
    target = 'price_usd'
    if target not in numeric_df.columns:
        print(f"Target variable {target} not found!")
        return
        
    y = numeric_df[target]
    X = numeric_df.drop(columns=[target, 'price_per_gb'], errors='ignore') # Price per GB leaks price entirely!
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"Training shapes: X={X_train.shape}, y={y_train.shape}")
    
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
        'XGBoost': XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
    }
    
    best_model = None
    best_r2 = -float('inf')
    best_name = ""
    
    results = []
    
    os.makedirs(model_dir, exist_ok=True)
    
    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        
        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        r2 = r2_score(y_test, predictions)
        
        results.append({
            'Model': name,
            'MAE': mae,
            'RMSE': rmse,
            'R2': r2
        })
        
        print(f"{name} Metrics -> MAE: {mae:.2f}, RMSE: {rmse:.2f}, R2: {r2:.4f}")
        
        # Save model locally
        joblib.dump(model, f"{model_dir}/{name.replace(' ', '_').lower()}.pkl")
        
        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_name = name
            
    print(f"\nBest Model: {best_name} with R2={best_r2:.4f}")
    
    # Save the feature columns so dashboard knows what features to expect
    joblib.dump(list(X.columns), f"{model_dir}/feature_columns.pkl")
    
    pd.DataFrame(results).to_csv(f"{model_dir}/evaluation_results.csv", index=False)
    
    return best_model

if __name__ == "__main__":
    train_and_evaluate()
