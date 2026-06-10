# test_message.py
from message_renderer import create_auction_message

if __name__ == "__main__":
    # Test data
    test_asset_data = {
        "name": "Bobotox",
        "series": "10",
        "card_number": "53",
        "supply": "45",
        "directory": "Dank",
        "mint_date": "2023-07-14",
        "image_url": "https://example.com/placeholder.jpg"
    }
    
    reserve_price = "0.15 BTC"
    
    message = create_auction_message(test_asset_data, reserve_price)
    print("Generated auction message:")
    print(message)