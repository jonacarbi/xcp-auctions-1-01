# test_scraper.py
import asyncio
from pepe_scraper import scrape_pepe_asset

async def test_scraping():
    """Test the scraper with a sample asset"""
    print("Testing pepe.wtf scraper...")
    try:
        asset_data = scrape_pepe_asset("PEPE")
        print("Scraped data:")
        for key, value in asset_data.items():
            print(f"  {key}: {value}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_scraping())