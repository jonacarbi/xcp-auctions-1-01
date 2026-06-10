"""
pepe_scraper.py

This module provides scraping utilities for single and bulk asset data from pepe.wtf.
It is used by the bot to fetch asset details for both single and multiple asset auctions, as described in README.md.

Main function:
    - scrape_pepe_asset(asset_name: str, headless: bool = True) -> dict
      Scrapes data for a single asset. For bulk, this is called repeatedly (see data_fetcher.py for async wrappers).

IMPORTANT: Never concatenate multiple asset names into one URL. Always call scrape_pepe_asset separately for each asset.

Helper (not used directly):
    - scrape_multiple_pepe_assets(asset_names: list[str], headless: bool = True) -> list[dict]
      Loops through asset_names and calls scrape_pepe_asset for each.

No changes to the original working logic have been made. Only documentation and comments were added for clarity and future maintainability.
"""
# pepe_scraper.py
def scrape_multiple_pepe_assets(asset_names: list[str], headless: bool = True) -> list[dict]:
    """
    Helper for bulk scraping: loops through asset_names and calls scrape_pepe_asset for each.
    Returns a list of asset data dicts.
    """
    return [scrape_pepe_asset(name, headless=headless) for name in asset_names]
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

def _random_delay(min_seconds: int = 0.5, max_seconds: int = 1):
    """
    Wait a minimal random amount of time for page load.
    """
    delay = random.uniform(min_seconds, max_seconds)  # Use uniform for fractional seconds
    logger.info(f"Delaying for {delay:.1f} seconds for page load...")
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
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-images")
    options.add_argument("--disable-background-timer-throttling")
    options.add_argument("--disable-backgrounding-occluded-windows")
    options.add_argument("--disable-renderer-backgrounding")
    options.add_argument("--disable-features=TranslateUI")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")

    # Install ChromeDriver and ensure it has execute permissions
    chromedriver_path = ChromeDriverManager().install()
    
    # On Windows, WebDriverManager returns the full path to chromedriver.exe
    # On Unix-like systems, it may return the path to the directory
    chromedriver_bin = Path(chromedriver_path)
    
    # If the path points to a directory, look for the executable inside
    if chromedriver_bin.is_dir():
        # Look for chromedriver executable in the directory
        possible_names = ["chromedriver.exe", "chromedriver"]
        for name in possible_names:
            candidate = chromedriver_bin / name
            if candidate.exists():
                chromedriver_bin = candidate
                break
    
    # Ensure the file is actually an executable and not a text file
    if not chromedriver_bin.exists() or chromedriver_bin.suffix == '.chromedriver':
        # If we got a non-executable file, search for the actual executable
        search_dir = chromedriver_bin.parent if chromedriver_bin.is_file() else chromedriver_bin
        for file in search_dir.rglob("chromedriver*"):
            if file.is_file() and file.suffix in ['.exe', ''] and 'THIRD_PARTY' not in file.name:
                chromedriver_bin = file
                break
    
    # Validate that we have a proper executable file
    if not chromedriver_bin.exists():
        raise FileNotFoundError(f"ChromeDriver executable not found at: {chromedriver_bin}")
    
    # Check if it's actually an executable by examining file header
    try:
        with open(chromedriver_bin, 'rb') as f:
            header = f.read(4)
            # Check for common executable headers
            valid_headers = [
                b'MZ',                      # Windows PE
                b'\x7fELF',                 # Linux ELF
                b'\xcf\xfa\xed\xfe',        # macOS Mach-O 64-bit
                b'\xce\xfa\xed\xfe',        # macOS Mach-O 32-bit
                b'\xfe\xed\xfa\xcf',        # macOS Mach-O reverse byte order
                b'\xfe\xed\xfa\xce'         # macOS Mach-O reverse byte order
            ]
            if not any(header.startswith(h) for h in valid_headers):
                raise ValueError(f"File at {chromedriver_bin} does not appear to be a valid executable (header: {header.hex()})")
    except Exception as e:
        logger.error(f"Error validating ChromeDriver executable: {e}")
        raise
    
    # Set execute permissions on Unix-like systems
    if os.name != 'nt':  # Not Windows
        os.chmod(chromedriver_bin, 0o755)
    
    logger.info(f"Using ChromeDriver binary at: {chromedriver_bin}")

    driver = webdriver.Chrome(service=Service(str(chromedriver_bin)), options=options)
    driver.implicitly_wait(3)  # Faster element search timeout
    
    # Give driver a moment to fully initialize
    time.sleep(1)
    logger.info("ChromeDriver initialized successfully")
    return driver

def scrape_pepe_asset(asset_name: str, headless: bool = True) -> dict:
    """
    Scrape asset data from pepe.wtf using Selenium with better error handling.
    """
    logger.info(f"Scraping data for asset: {asset_name}")
    print(f"[DEBUG] scrape_pepe_asset called for asset_name: '{asset_name}'")
    driver = None
    try:
        driver = _setup_driver(headless=headless)

        # Give the first page load a bit more time
        logger.info("Driver launched. Allowing initial page load...")
        time.sleep(2)  # Need some time for first page load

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
                time.sleep(1)  # Allow page to load properly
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
                time.sleep(0.2)  # Minimal delay
                search_results = driver.find_elements(By.CSS_SELECTOR, "a[href*='pepe'], a[href*='asset']")
                if search_results:
                    first_result = search_results[0]
                    asset_url = first_result.get_attribute("href")
                    logger.info(f"Found search result: {asset_url}")
                    driver.get(asset_url)
                    time.sleep(0.2)  # Minimal delay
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
        time.sleep(0.2)  # Quick final delay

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