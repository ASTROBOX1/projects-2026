import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def generate_eda(input_csv="data/processed/clean_smartphones.csv", output_dir="data/eda_plots"):
    print(f"Loading cleaned data from {input_csv} for EDA...")
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return

    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid")

    # 1. Price Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['price_usd'], bins=30, kde=True, color='skyblue')
    plt.title('Distribution of Smartphone Prices (USD)')
    plt.xlabel('Price (USD)')
    plt.ylabel('Frequency')
    plt.savefig(f"{output_dir}/price_distribution.png")
    plt.close()

    # 2. Brand Price Comparison
    plt.figure(figsize=(12, 6))
    sns.boxplot(x='brand', y='price_usd', data=df)
    plt.title('Smartphone Prices by Brand (USD)')
    plt.xlabel('Brand')
    plt.ylabel('Price (USD)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/brand_price_comparison.png")
    plt.close()

    # 3. RAM vs Price
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='ram', y='price_usd', hue='brand', data=df, s=100, alpha=0.7)
    plt.title('RAM vs Price (USD)')
    plt.xlabel('RAM (GB)')
    plt.ylabel('Price (USD)')
    plt.savefig(f"{output_dir}/ram_vs_price.png")
    plt.close()

    # 4. Storage vs Price
    plt.figure(figsize=(10, 6))
    sns.violinplot(x='storage', y='price_usd', data=df, inner="quartile")
    plt.title('Storage vs Price (USD)')
    plt.xlabel('Storage (GB)')
    plt.ylabel('Price (USD)')
    plt.savefig(f"{output_dir}/storage_vs_price.png")
    plt.close()

    # 5. Price trend over time (Release Year)
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='release_year', y='price_usd', estimator='mean', errorbar=None, data=df, marker='o')
    plt.title('Average Price Trend over Release Years (USD)')
    plt.xlabel('Release Year')
    plt.ylabel('Average Price (USD)')
    plt.xticks(df['release_year'].unique().astype(int))
    plt.grid(True)
    plt.savefig(f"{output_dir}/price_trend.png")
    plt.close()

    print(f"EDA plots generated successfully in '{output_dir}'.")

if __name__ == "__main__":
    generate_eda()
