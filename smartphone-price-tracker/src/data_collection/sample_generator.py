import random
import pandas as pd
from datetime import datetime, timedelta

def generate_sample_data(output_path, num_records=1000):
    """
    Generates realistic looking smartphone data for the project.
    """
    brands = ['Samsung', 'Apple', 'Xiaomi', 'Oppo', 'Vivo', 'Realme']
    models_by_brand = {
        'Samsung': ['Galaxy S24 Ultra', 'Galaxy S23', 'Galaxy A54', 'Galaxy Z Fold5'],
        'Apple': ['iPhone 15 Pro Max', 'iPhone 15', 'iPhone 14 Pro', 'iPhone 13'],
        'Xiaomi': ['13 Pro', 'Redmi Note 12', 'Poco F5'],
        'Oppo': ['Find X5 Pro', 'Reno 10', 'A78'],
        'Vivo': ['X90 Pro', 'V27', 'Y36'],
        'Realme': ['11 Pro+', 'C55', 'GT Neo 5']
    }
    
    ram_options = [4, 6, 8, 12, 16]
    storage_options = [64, 128, 256, 512, 1024]
    
    processors = ['Snapdragon 8 Gen 2', 'A16 Bionic', 'A17 Pro', 'Dimensity 9200', 'Exynos 2200', 'Snapdragon 778G']
    
    stores = ['Amazon AE', 'Noon', 'Sharaf DG', 'Jumbo Electronics']
    
    data = []
    
    for _ in range(num_records):
        brand = random.choice(brands)
        phone_name = random.choice(models_by_brand[brand])
        ram = random.choice(ram_options)
        
        # Make storage realistic based on RAM
        if ram <= 6:
            storage = random.choice([64, 128])
        elif ram == 8:
            storage = random.choice([128, 256])
        else:
            storage = random.choice([256, 512, 1024])
            
        processor = random.choice(processors)
        release_year = random.choice([2021, 2022, 2023, 2024])
        
        # Base price calculation
        base_price = 100 * (ram/4) + 100 * (storage/128)
        if brand == 'Apple':
            base_price *= 1.5
        elif brand == 'Samsung':
            base_price *= 1.3
        
        # Adjust for year
        year_discount = (2024 - release_year) * 0.15
        base_price *= (1 - year_discount)
        
        price = max(400, round(base_price * random.uniform(0.9, 1.1) * 3.67)) # Approximate AED
        
        store = random.choice(stores)
        
        # Let's generate a timestamp over the last year to simulate price history
        days_ago = random.randint(0, 365)
        timestamp = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d %H:%M:%S')
        
        # Occasionally inject missing values or outliers for cleaning pipeline testing
        if random.random() < 0.05:
            ram = None
        if random.random() < 0.02:
            price = price * 10
        
        record = {
            'phone_name': f"{brand} {phone_name}",
            'brand': brand,
            'ram': ram,
            'storage': storage,
            'processor': processor,
            'release_year': release_year,
            'price': price,
            'currency': 'AED',
            'store_name': store,
            'country': 'UAE',
            'timestamp': timestamp
        }
        data.append(record)
        
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"Sample data generated and saved to {output_path}")

if __name__ == "__main__":
    generate_sample_data("data/raw/smartphones.csv")
