# message_renderer.py
def create_auction_message_text(asset_data: dict, reserve_price: str) -> str:
    """
    Create a stylized auction message with box-drawing characters
    """
    # Create the header part with box drawing characters
    header = "╔════════════════════════════╗"
    
    # Asset image placeholder (in actual implementation, image is sent separately)
    image_placeholder = "║          [ASSET IMG]       ║"
    
    separator = "╠════════════════════════════╣"
    
    # Create the content part
    content_lines = [
        f"║ Asset:  {asset_data['name']:<19}║",
        f"║ Series {asset_data['series']:<2} | Card {asset_data['card_number']:<9}║",
        f"║ Supply: {asset_data['supply']:<19}║",
        f"║ Directory: {asset_data['directory']:<15}║",
        f"║ Minted: {asset_data['mint_date']:<18}║",
        f"║ Reserve: {reserve_price:<18}║"
    ]
    
    footer = "╚════════════════════════════╝"
    
    # Combine all parts
    message_parts = [header, image_placeholder, separator] + content_lines + [footer]
    return "\n".join(message_parts)

def create_enhanced_auction_message(asset_data: dict, reserve_price: str) -> str:
    """
    Create an enhanced auction message with special characters and better formatting
    """
    message = f"""```
✦━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━✦
║              🎴 ASSET DETAILS 🎴              ║
╠════════════════════════════════════════╣
║ 🏷️  Asset:    {asset_data['name']:<22} ║
║ 🔢  Series:   {asset_data['series']:<3} │ Card: {asset_data['card_number']:<10} ║
║ 🔢  Supply:   {asset_data['supply']:<22} ║
║ 📁  Directory: {asset_data['directory']:<20} ║
║ 📅  Minted:   {asset_data['mint_date']:<22} ║
║ 💰  Reserve:  {reserve_price:<22} ║
✦━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━✦
```"""
    return message