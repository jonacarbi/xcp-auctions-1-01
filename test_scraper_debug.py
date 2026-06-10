# test_scraper_debug.py
from pepe_scraper import scrape_pepe_asset
import logging

# Enable detailed logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("Testing pepe.wtf scraper with detailed debugging...")
try:
    print("Scraping RAREPEPE...")
    data = scrape_pepe_asset("RAREPEPE")
    print("\n--- RESULTS ---")
    for key, value in data.items():
        print(f"{key:15}: {value}")
except Exception as e:
    print(f"Error occurred: {e}")
    import traceback
    traceback.print_exc()