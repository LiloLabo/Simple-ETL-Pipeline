import pandas as pd
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DEFAULT_OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "products.csv")


def load_to_csv(df, filepath=DEFAULT_OUTPUT_PATH):
    """Load DataFrame to CSV file."""
    try:
        df.to_csv(filepath, index=False)
        logger.info(f"Data loaded to {filepath}")
        return True
    except Exception as e:
        logger.error(f"Error loading to CSV: {e}")
        raise


def load_to_google_sheets(df, credentials_path=None):
    """Load DataFrame to Google Sheets (optional)."""
    try:
        if credentials_path is None or not os.path.exists(credentials_path):
            logger.warning("Google Sheets credentials not found. Skipping Google Sheets upload.")
            return False
        
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path,
            scopes=["https://www.googleapis.com/auth/spreadsheets"]
        )
        
        service = build("sheets", "v4", credentials=credentials)
        
        spreadsheet_id = os.environ.get("GOOGLE_SHEETS_ID")
        if not spreadsheet_id:
            logger.warning("GOOGLE_SHEETS_ID not set. Skipping Google Sheets upload.")
            return False
        
        values = [df.columns.tolist()] + df.values.tolist()
        
        body = {"values": values}
        
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id,
            range="Sheet1!A1",
            valueInputOption="RAW",
            body=body
        ).execute()
        
        logger.info(f"Data loaded to Google Sheets: {result.get('updates').get('updatedCells')} cells")
        return True
    
    except ImportError:
        logger.warning("Google Sheets libraries not available. Skipping upload.")
        return False
    except Exception as e:
        logger.error(f"Error loading to Google Sheets: {e}")
        return False


def load_data(df, csv_path=DEFAULT_OUTPUT_PATH, credentials_path=None):
    """Main loading function."""
    try:
        success = load_to_csv(df, csv_path)
        
        if credentials_path and os.path.exists(credentials_path):
            load_to_google_sheets(df, credentials_path)
        
        return success
    except Exception as e:
        logger.error(f"Error in load_data: {e}")
        raise


if __name__ == "__main__":
    import sys
    sys.path.append("..")
    from extract import extract_all_data
    from transform import transform_data
    
    df = extract_all_data(pages=5)
    df_transformed = transform_data(df)
    load_data(df_transformed)
