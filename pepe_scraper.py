# pepe_scraper.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path
import time
import logging
import random
import os
import re

logger = logging.getLogger(__name__)

def _random_delay(min_seconds: int = 3, max_seconds: int =5):
    """
    Wait a random amount of time, always >= min_seconds (never below 3S).
    """
    delay = random.randint(min_seconds, max_seconds)
    logger.info(f"Delaying for {delay} seconds (minimum {min_seconds}) to allow full page load...")
    time.sleep(delay)

def _setup_driver(headless: bool = True) -> webdriver.Chrome:
    """
    Setup Chrome WebDriver with correct binary path, permissions, and options.
    headless=True runs silently; headless=False shows Chrome process.
    """
    options = Options()
    if headless:
        options.add_argument("--headless=new")  # new headless mode for Chrome >=109
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")

    # Install ChromeDriver and ensure it has execute permissions
    chromedriver_path = ChromeDriverManager().install()
    chromedriver_bin = Path(chromedriver_path).parent / "chromedriver"
    if not chromedriver_bin.exists():
        chromedriver_bin = Path(chromedriver_path)  # fallback
    os.chmod(chromedriver_bin, 0o755)
    logger.info(f"Using ChromeDriver binary at: {chromedriver_bin}")

    driver = webdriver.Chrome(service=Service(str(chromedriver_bin)), options=options)
    driver.implicitly_wait(10)  # default wait for element search
    return driver

def scrape_pepe_asset(asset_name: str, headless: bool = True) -> dict:
    """
    Scrape asset data from pepe.wtf using Selenium with better error handling.
    """
    logger.info(f"Scraping data for asset: {asset_name}")
    driver = None
    try:
        driver = _setup_driver(headless=headless)

        # Initial delay to allow full page load
        logger.info("Driver launched. Waiting at least 10s for initial page load...")
        _random_delay()

        # Determine URLs to try
        urls_to_try = [f"https://pepe.wtf/asset/{asset_name}"]
        if asset_name.upper() == "RAREPEPE":
            urls_to_try = [
                "https://pepe.wtf/asset/RAREPEPE",
                "https://pepe.wtf/assets/RAREPEPE",
                "https://pepe.wtf/pepes/RAREPEPE"
            ]

        asset_found = False
        for url in urls_to_try:
            logger.info(f"Trying URL: {url}")
            try:
                driver.get(url)
                _random_delay()
                page_source = driver.page_source.lower()
                current_url = driver.current_url.lower()
                if "asset" in current_url or "pepe" in page_source or "series" in page_source:
                    asset_found = True
                    logger.info(f"Found asset page at: {url}")
                    break
            except Exception as e:
                logger.warning(f"Failed to load {url}: {e}")

        # Search fallback if direct URL fails
        if not asset_found:
            logger.info("Direct URL failed. Trying search...")
            search_url = f"https://pepe.wtf/search?q={asset_name}"
            try:
                driver.get(search_url)
                _random_delay()
                search_results = driver.find_elements(By.CSS_SELECTOR, "a[href*='pepe'], a[href*='asset']")
                if search_results:
                    first_result = search_results[0]
                    asset_url = first_result.get_attribute("href")
                    logger.info(f"Found search result: {asset_url}")
                    driver.get(asset_url)
                    _random_delay()
                    asset_found = True
                else:
                    logger.warning("No search results found")
            except Exception as e:
                logger.warning(f"Search approach failed: {e}")

        if not asset_found:
            logger.error("Could not find asset page")
            raise Exception("Asset not found")

        # Scrape asset details
        logger.info("Scraping asset page...")
        _random_delay()

        # Default values
        name = asset_name
        series = "Unknown"
        card_number = "Unknown"
        supply = "Unknown"
        directory = "Unknown"
        mint_date = "Unknown"
        image_url = "https://placehold.co/600x400/4a4a4a/ffffff?text=Asset+Image"

        # Attempt to get asset name from page
        possible_name_selectors = ["h1", "title", "[class*='title']", "[class*='name']", ".asset-title", ".asset-name"]
        for selector in possible_name_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and elements[0].text.strip():
                    name = elements[0].text.strip()
                    logger.info(f"Found asset name: {name}")
                    break
            except:
                continue

        # Extract details from text
        try:
            text_elements = driver.find_elements(By.CSS_SELECTOR, "div, span, p, td, th, li, .detail, .info, .metadata")
            all_text = " ".join([elem.text for elem in text_elements if elem.text.strip()])
            logger.info(f"Page text preview: {all_text[:1000]}...")

            # Series
            series_matches = re.findall(r"[Ss]eries\s*#?(\d+)", all_text)
            if series_matches:
                series = series_matches[0]
                logger.info(f"Found series: {series}")

            # Card
            card_matches = re.findall(r"[Cc]ard\s*#?(\d+)", all_text)
            if card_matches:
                card_number = card_matches[0]
                logger.info(f"Found card: {card_number}")

            # Supply
            supply_matches = re.findall(r"[Ss]upply[^\d]*([\d,]+)", all_text)
            if supply_matches:
                supply = supply_matches[0]
                logger.info(f"Found supply: {supply}")

            # Collection / directory
            collection_matches = re.findall(r"[Cc]ollection[^\w]*([A-Za-z\s]+)", all_text)
            if collection_matches:
                # Take the first match
                raw_dir = collection_matches[0].strip()
                # Remove trailing words that match known unwanted keywords
                raw_dir = re.sub(r"\bSeries\b.*", "", raw_dir, flags=re.IGNORECASE)
                # Remove extra whitespace
                directory = raw_dir.strip()
                logger.info(f"Found directory: {directory}")

            # Mint date / issuance
            issuance_matches = re.findall(r"[Ii]ssuance[^\w]*([A-Za-z]+\s*\d{4})", all_text)
            if issuance_matches:
                mint_date = issuance_matches[0].strip()
                logger.info(f"Found mint date: {mint_date}")
            else:
                date_matches = re.findall(r"([A-Za-z]+\s*\d{4})", all_text)
                if date_matches:
                    mint_date = date_matches[0]
                    logger.info(f"Found mint date: {mint_date}")
        except Exception as e:
            logger.warning(f"Error extracting details: {e}")

        # Scrape image
        try:
            image_selectors = ["img[class*='asset']", "img[src*='pepe']", "img[alt*='asset']", ".asset-image img", "[class*='image'] img", "img[data-src]", "img[src]"]
            for selector in image_selectors:
                try:
                    image_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if image_elements:
                        img_elem = image_elements[0]
                        image_url = img_elem.get_attribute("data-src") or img_elem.get_attribute("src")
                        if image_url and not image_url.startswith("data:"):
                            if image_url.startswith("//"):
                                image_url = "https:" + image_url
                            elif image_url.startswith("/"):
                                image_url = "https://pepe.wtf" + image_url
                            logger.info(f"Found image URL: {image_url}")
                            break
                except:
                    continue
        except Exception as e:
            logger.warning(f"Could not scrape image: {e}")

        result = {
            "name": name,
            "series": series,
            "card_number": card_number,
            "supply": supply,
            "directory": directory,
            "mint_date": mint_date,
            "image_url": image_url
        }
        logger.info(f"Successfully scraped asset data: {result}")
        return result

    except Exception as e:
        logger.error(f"Error during scraping: {e}")
        return {
            "name": asset_name,
            "series": "Unknown",
            "card_number": "Unknown",
            "supply": "Unknown",
            "directory": "Unknown",
            "mint_date": "Unknown",
            "image_url": "https://placehold.co/600x400/4a4a4a/ffffff?text=Asset+Image"
        }
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Testing pepe.wtf scraper...")
    try:
        data = scrape_pepe_asset("RAREPEPE", headless=False)
        print("\nScraped data:")
        for key, value in data.items():
            print(f"  {key}: {value}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()