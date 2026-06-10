"""
data_fetcher.py

This module provides async wrappers for scraping single and multiple asset data from pepe.wtf.
It is used by the bot to fetch asset details for both single and bulk auctions, as described in README.md.

Main functions:
    - fetch_asset_data(asset_name: str) -> dict: Fetches data for a single asset (used in /auction flow).
    - fetch_multiple_asset_data(asset_names: list[str]) -> list[dict]: Fetches data for multiple assets (used in /bulk_auction flow).
Both use the synchronous scrape_pepe_asset from pepe_scraper.py, running in a thread for async compatibility.

No changes to the original working logic have been made. Only documentation and comments were added for clarity and future maintainability.
"""
# data_fetcher.py
import asyncio
from pepe_scraper import scrape_pepe_asset
import logging

logger = logging.getLogger(__name__)

async def fetch_asset_data(asset_name: str) -> dict:
    """
    Fetch data for a single asset (used in /auction flow).
    """
    logger.info(f"[SINGLE] Fetching data for asset: '{asset_name}'")
    print(f"[DEBUG] [fetch_asset_data] Called with asset_name: '{asset_name}' (len: {len(asset_name)})")
    try:
        # Run the blocking scrape in a thread
        asset_data = await asyncio.to_thread(scrape_pepe_asset, asset_name)
        logger.info(f"[SINGLE] Successfully fetched data for '{asset_name}' - got: {asset_data.get('name')}")
        return asset_data
    except Exception as e:
        logger.error(f"[SINGLE] Error fetching data for '{asset_name}': {e}")
        raise

async def fetch_multiple_asset_data(asset_names: list[str]) -> list[dict]:
    """
    Fetch data for multiple assets (used in /bulk_auction flow).
    Returns a list of asset data dicts (one per asset name).

    WARNING: Never concatenate asset names. Each asset is fetched individually.
    """
    logger.info(f"Fetching data for {len(asset_names)} assets individually")
    print(f"[DEBUG] [data_fetcher] fetch_multiple_asset_data received asset_names: {asset_names} (type: {type(asset_names)})")
    for idx, name in enumerate(asset_names):
        print(f"[DEBUG] [data_fetcher] asset_names[{idx}]: '{name}' (len: {len(name)})")
        logger.info(f"Will fetch asset #{idx+1}: '{name}'")
    # Each fetch_asset_data call fetches a single asset (calls scrape_pepe_asset for one asset only)
    results = []
    
    # Process each asset individually and sequentially to avoid overwhelming the website
    for i, asset_name in enumerate(asset_names):
        try:
            logger.info(f"Fetching data for asset '{asset_name}' ({i+1}/{len(asset_names)})...")
            data = await fetch_asset_data(asset_name)
            
            # Ensure the asset name is preserved correctly
            if data.get('name') != asset_name and 'error' not in data:
                logger.warning(f"Asset name mismatch: requested '{asset_name}', got '{data.get('name')}'")
                # If the scraped name doesn't match and seems generic, use the requested name
                if data.get('name') in ['Contact us', 'Asset Not Found', 'Unknown']:
                    data['name'] = asset_name
            
            results.append(data)
            logger.info(f"Successfully fetched data for '{asset_name}' - got: {data.get('name')}")
            
        except Exception as e:
            logger.warning(f"Could not fetch data for asset '{asset_name}': {e}")
            results.append({'name': asset_name, 'error': str(e)})
    
    logger.info(f"Completed fetching data for {len(results)} assets")
    return results