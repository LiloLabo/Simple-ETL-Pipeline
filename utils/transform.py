import pandas as pd
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EXCHANGE_RATE = 16000


def convert_price_to_rupiah(df):
    """Convert USD price to IDR (Rupiah)."""
    try:
        df = df.copy()
        df["Price"] = df["Price"].apply(
            lambda x: float(x) * EXCHANGE_RATE if pd.notna(x) and isinstance(x, (int, float)) else x
        )
        logger.info("Converted price to IDR")
        return df
    except Exception as e:
        logger.error(f"Error converting price: {e}")
        raise


def clean_rating(df):
    """Clean rating column - ensure it's float and valid."""
    try:
        df = df.copy()
        
        def parse_rating(val):
            if pd.isna(val):
                return None
            if isinstance(val, (int, float)):
                return float(val) if 0 <= float(val) <= 5 else None
            val_str = str(val)
            if "Invalid" in val_str or "/" not in val_str:
                return None
            match = re.search(r'(\d+\.?\d*)', val_str)
            if match:
                rating = float(match.group(1))
                return rating if 0 <= rating <= 5 else None
            return None
        
        df["Rating"] = df["Rating"].apply(parse_rating)
        logger.info("Cleaned rating column")
        return df
    except Exception as e:
        logger.error(f"Error cleaning rating: {e}")
        raise


def clean_colors(df):
    """Clean colors column - extract only numbers."""
    try:
        df = df.copy()
        
        def parse_colors(val):
            if pd.isna(val):
                return None
            if isinstance(val, int):
                return val
            val_str = str(val)
            match = re.search(r'(\d+)', val_str)
            if match:
                return int(match.group(1))
            return None
        
        df["Colors"] = df["Colors"].apply(parse_colors)
        logger.info("Cleaned colors column")
        return df
    except Exception as e:
        logger.error(f"Error cleaning colors: {e}")
        raise


def clean_size(df):
    """Clean size column - remove 'Size: ' prefix."""
    try:
        df = df.copy()
        
        def parse_size(val):
            if pd.isna(val):
                return None
            val_str = str(val).strip()
            val_str = val_str.replace("Size:", "").strip()
            valid_sizes = ["XS", "S", "M", "L", "XL", "XXL", "XXXL", "X", "SM"]
            if val_str.upper() in [s.upper() for s in valid_sizes]:
                return val_str.upper()
            return val_str if val_str else None
        
        df["Size"] = df["Size"].apply(parse_size)
        logger.info("Cleaned size column")
        return df
    except Exception as e:
        logger.error(f"Error cleaning size: {e}")
        raise


def clean_gender(df):
    """Clean gender column - remove 'Gender: ' prefix."""
    try:
        df = df.copy()
        
        def parse_gender(val):
            if pd.isna(val):
                return None
            val_str = str(val).strip()
            val_str = val_str.replace("Gender:", "").strip()
            return val_str if val_str else None
        
        df["Gender"] = df["Gender"].apply(parse_gender)
        logger.info("Cleaned gender column")
        return df
    except Exception as e:
        logger.error(f"Error cleaning gender: {e}")
        raise


def remove_invalid_titles(df):
    """Remove rows with invalid titles like 'Unknown Product' or image filenames."""
    try:
        df = df.copy()
        initial_count = len(df)
        
        invalid_patterns = [
            r'unknown', r'dos-.*\.jpeg', r'image.*\.jpeg', r'\.jpeg$', 
            r'Unknown Product', r'invalid', r'n/a', r'null', r'none'
        ]
        
        mask = df["Title"].apply(
            lambda x: not any(
                re.search(pattern, str(x).lower()) for pattern in invalid_patterns
            ) if pd.notna(x) else False
        )
        
        df = df[mask]
        removed = initial_count - len(df)
        logger.info(f"Removed {removed} invalid titles")
        return df
    except Exception as e:
        logger.error(f"Error removing invalid titles: {e}")
        raise


def remove_duplicates(df):
    """Remove duplicate rows."""
    try:
        df = df.copy()
        initial_count = len(df)
        df = df.drop_duplicates()
        removed = initial_count - len(df)
        logger.info(f"Removed {removed} duplicate rows")
        return df
    except Exception as e:
        logger.error(f"Error removing duplicates: {e}")
        raise


def remove_nulls(df):
    """Remove rows with null values."""
    try:
        df = df.copy()
        initial_count = len(df)
        df = df.dropna()
        removed = initial_count - len(df)
        logger.info(f"Removed {removed} null rows")
        return df
    except Exception as e:
        logger.error(f"Error removing nulls: {e}")
        raise


def transform_data(df):
    """Main transformation function that applies all cleaning steps."""
    try:
        df = convert_price_to_rupiah(df)
        df = clean_rating(df)
        df = clean_colors(df)
        df = clean_size(df)
        df = clean_gender(df)
        df = remove_invalid_titles(df)
        df = remove_duplicates(df)
        df = remove_nulls(df)
        
        df = df.reset_index(drop=True)
        logger.info(f"Transformation complete. Final row count: {len(df)}")
        return df
    except Exception as e:
        logger.error(f"Error in transform_data: {e}")
        raise


if __name__ == "__main__":
    import sys
    sys.path.append("..")
    from extract import extract_all_data
    
    df = extract_all_data(pages=5)
    df_transformed = transform_data(df)
    print(df_transformed.head())
    print(f"Final count: {len(df_transformed)}")
