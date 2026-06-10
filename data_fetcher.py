# data_fetcher.py
from pepe_scraper import scrape_pepe_asset
import logging

logger = logging.getLogger(__name__)

async def fetch_asset_data(asset_name: str) -> dict:
    """
    Fetch asset metadata from pepe.wtf
    """
    logger.info(f"Fetching data for asset: {asset_name}")
    try:
        # Use the working scraper
        asset_data = scrape_pepe_asset(asset_name)
        logger.info(f"Successfully fetched data for {asset_name}")
        return asset_data
    except Exception as e:
        logger.error(f"Error fetching data for {asset_name}: {e}")
        raise