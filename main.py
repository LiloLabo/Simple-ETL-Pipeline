import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.extract import extract_all_data
from utils.transform import transform_data
from utils.load import load_data


def run_etl_pipeline(pages=50, output_path="products.csv"):
    """Run the complete ETL pipeline."""
    print("=" * 50)
    print("Starting ETL Pipeline")
    print("=" * 50)
    
    print("\n[1/3] EXTRACT: Scraping data from Fashion Studio...")
    df = extract_all_data(pages=pages)
    print(f"   Extracted: {len(df)} rows")
    
    print("\n[2/3] TRANSFORM: Cleaning and transforming data...")
    df_transformed = transform_data(df)
    print(f"   Transformed: {len(df_transformed)} rows")
    print(f"   Columns: {list(df_transformed.columns)}")
    
    print("\n[3/3] LOAD: Saving data to CSV...")
    load_data(df_transformed, csv_path=output_path)
    print(f"   Saved to: {output_path}")
    
    print("\n" + "=" * 50)
    print("ETL Pipeline completed successfully!")
    print("=" * 50)
    
    return df_transformed


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Fashion Studio ETL Pipeline")
    parser.add_argument("--pages", type=int, default=50, help="Number of pages to scrape (default: 50)")
    parser.add_argument("--output", type=str, default="products.csv", help="Output CSV path")
    
    args = parser.parse_args()
    
    run_etl_pipeline(pages=args.pages, output_path=args.output)
