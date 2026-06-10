import asyncio
import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pepe_scraper import scrape_multiple_pepe_assets
from data_fetcher import fetch_multiple_asset_data

async def test_multiple_assets():
    # Test with multiple asset names
    asset_names = ["RAREPEPE", "HOMERDANK"]
    print(f"Testing with asset names: {asset_names}")
    
    # Test the scraper function directly
    print("\n--- Testing scrape_multiple_pepe_assets ---")
    try:
        results = scrape_multiple_pepe_assets(asset_names)
        for i, result in enumerate(results):
            print(f"Asset {i+1}: {result['name']} - Image URL: {result['image_url']}")
    except Exception as e:
        print(f"Error in scrape_multiple_pepe_assets: {e}")
    
    # Test the async data fetcher
    print("\n--- Testing fetch_multiple_asset_data ---")
    try:
        results = await fetch_multiple_asset_data(asset_names)
        for i, result in enumerate(results):
            print(f"Asset {i+1}: {result.get('name', 'Unknown')} - Image URL: {result.get('image_url', 'Unknown')}")
    except Exception as e:
        print(f"Error in fetch_multiple_asset_data: {e}")

if __name__ == "__main__":
    asyncio.run(test_multiple_assets())
