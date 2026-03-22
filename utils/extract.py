import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "https://fashion-studio.dicoding.dev"


def scrape_page(page_num):
    """Scrape a single page from fashion-studio website."""
    try:
        if page_num == 1:
            url = BASE_URL
        else:
            url = f"{BASE_URL}/page{page_num}"
        
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        products = []
        
        product_cards = soup.find_all("div", class_="collection-card")
        
        for card in product_cards:
            product = {}
            
            title_elem = card.find("h3", class_="product-title")
            product["Title"] = title_elem.text.strip() if title_elem else None
            
            price_elem = card.find("span", class_="price")
            if not price_elem:
                price_elem = card.find("p", class_="price")
            
            if price_elem:
                price_text = price_elem.text.strip()
                if "$" in price_text:
                    try:
                        price_match = re.search(r'\$(\d+\.?\d*)', price_text)
                        product["Price"] = float(price_match.group(1)) if price_match else None
                    except (ValueError, AttributeError):
                        product["Price"] = None
                else:
                    product["Price"] = None
            else:
                product["Price"] = None
            
            rating_value = None
            details = card.find_all("p")
            for detail in details:
                text = detail.text.strip()
                if "Rating:" in text or "⭐" in text:
                    rating_match = re.search(r'([\d.]+)\s*/\s*5', text)
                    if rating_match:
                        rating_value = float(rating_match.group(1))
                        break
                    elif "Invalid" not in text and "Not Rated" not in text:
                        num_match = re.search(r'([\d.]+)', text)
                        if num_match:
                            rating_value = float(num_match.group(1))
                            break
            
            product["Rating"] = rating_value
            
            colors_value = None
            for detail in details:
                text = detail.text.strip()
                if "Colors" in text:
                    colors_match = re.search(r'(\d+)', text)
                    if colors_match:
                        colors_value = int(colors_match.group(1))
                        break
            product["Colors"] = colors_value
            
            size_value = None
            for detail in details:
                text = detail.text.strip()
                if "Size:" in text:
                    size_match = re.search(r'Size:\s*([A-Za-z]+)', text)
                    if size_match:
                        size_value = size_match.group(1)
                    else:
                        size_value = text.replace("Size:", "").strip()
                    break
            product["Size"] = size_value
            
            gender_value = None
            for detail in details:
                text = detail.text.strip()
                if "Gender:" in text:
                    gender_match = re.search(r'Gender:\s*([A-Za-z]+)', text)
                    if gender_match:
                        gender_value = gender_match.group(1)
                    else:
                        gender_value = text.replace("Gender:", "").strip()
                    break
            product["Gender"] = gender_value
            
            products.append(product)
        
        logger.info(f"Scraped {len(products)} products from page {page_num}")
        return products
    
    except requests.RequestException as e:
        logger.error(f"Error scraping page {page_num}: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error on page {page_num}: {e}")
        return []


def extract_all_data(pages=50):
    """Extract data from all pages."""
    try:
        all_products = []
        timestamp = datetime.now().isoformat()
        
        for page in range(1, pages + 1):
            products = scrape_page(page)
            for product in products:
                product["timestamp"] = timestamp
            all_products.extend(products)
        
        df = pd.DataFrame(all_products)
        logger.info(f"Extracted {len(df)} total products")
        return df
    
    except Exception as e:
        logger.error(f"Error in extract_all_data: {e}")
        raise


if __name__ == "__main__":
    df = extract_all_data()
    print(df.head())
    print(f"Total products: {len(df)}")
