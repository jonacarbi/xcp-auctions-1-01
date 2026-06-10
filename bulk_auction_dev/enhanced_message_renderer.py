import re

def get_visual_length(text_with_html):
    # Remove HTML tags for length calculation
    clean_text = re.sub(r'<[^>]+>', '', text_with_html)
    return len(clean_text)

"""
enhanced_message_renderer.py

This module provides functions to generate stylized auction messages for both single and bulk NFT asset auctions.
It is used by the bot to create Telegram-ready messages with the correct structure:
  - For single asset: header, asset name hyperlinked, details in a box.
  - For bulk: one header at the top, then for each asset: asset name hyperlinked outside the box, details in a box, stacked vertically.
See README.md for full message structure.
"""

def create_cypherpunk_auction_message(asset_data: dict, reserve_price: str) -> str:
    """
    [LEGACY/ALT] Create a professional auction message with Pepe green background (not used in main flow).
    """
    name = asset_data.get('name', 'Unknown')
    series = asset_data.get('series', 'Unknown')
    card_number = asset_data.get('card_number', 'Unknown')
    supply = asset_data.get('supply', 'Unknown')
    directory = asset_data.get('directory', 'Unknown')
    mint_date = asset_data.get('mint_date', 'Unknown')

    # Display name truncated if too long
    display_name = name if len(name) <= 25 else name[:22] + "..."
    
    # URL encode the name for the hyperlink
    url_encoded_name = name.replace(" ", "%20")

    # Hyperlinked asset name (outside pre block)
    asset_name_link = f"🎴 <a href=\"https://tokenscan.io/asset/{url_encoded_name}\"><b>{display_name}</b></a>"

    # Pre block content
    BOX_WIDTH = 40 # Target width for the pre block
    
    lines_with_html = [
        f"🔢 Series <b>{series}</b>, Card <b>{card_number}</b>",
        f"🔢 Supply: <b>{supply}</b>",
        f"📁 Directory: <b>{directory}</b>",
        f"📅 Minted: <b>{mint_date}</b>",
        f"💰 Reserve: <b>{reserve_price}</b>"
    ]

    padded_lines = []
    for line_html in lines_with_html:
        line_visual_length = get_visual_length(line_html)
        padding_right_for_line = BOX_WIDTH - line_visual_length
        padded_lines.append(line_html + " " * padding_right_for_line)

    pre_block_content = "\n".join(padded_lines)

    message = f"""{asset_name_link}\n\n<pre><code class=\"language-green\">
{pre_block_content}\n</code></pre>"""
    return message


def create_enhanced_auction_message(asset_data: dict, reserve_price: str) -> str:
    """
    Create a stylized auction message for a single asset, with header, asset name hyperlinked, and details in a box.
    Used for /auction command (single asset).
    """
    name = asset_data.get('name', 'Unknown')
    series = asset_data.get('series', 'Unknown')
    card_number = asset_data.get('card_number', 'Unknown')
    supply = asset_data.get('supply', 'Unknown')
    directory = asset_data.get('directory', 'Unknown')
    mint_date = asset_data.get('mint_date', 'Unknown')

    display_name = name if len(name) <= 25 else name[:22] + "..."
    
    # URL encode the name for the hyperlink
    url_encoded_name = name.replace(" ", "%20")

    # Hyperlinked asset name (outside pre block)
    asset_name_link = f"🎴 <a href=\"https://tokenscan.io/asset/{url_encoded_name}\"><b>{display_name}</b></a>"

    # Plain text for "Jona Carbi's Pop ups" with emojis and bold
    jona_carbis_pop_ups_text = "✨📢 <b>Jona Carbi's Pop ups</b> 📢✨"

    # Pre block content
    BOX_WIDTH = 40 # Target width for the pre block
    
    lines_with_html = [
        f"🔢 Series <b>{series}</b>, Card <b>{card_number}</b>",
        f"🔢 Supply: <b>{supply}</b>",
        f"📁 Directory: <b>{directory}</b>",
        f"📅 Minted: <b>{mint_date}</b>",
        f"💰 Reserve: <b>{reserve_price}</b>"
    ]

    padded_lines = []
    for line_html in lines_with_html:
        line_visual_length = get_visual_length(line_html)
        padding_right_for_line = BOX_WIDTH - line_visual_length
        padded_lines.append(line_html + " " * padding_right_for_line)

    pre_block_content = "\n".join(padded_lines)

    # Construct message using concatenation
    message = asset_name_link + "\n" + \
              jona_carbis_pop_ups_text + "\n\n" + \
              "<pre><code>\n" + \
              pre_block_content + "\n" + \
              "</code></pre>"
    return message


def create_bulk_auction_message(all_asset_data: list[dict], reserve_prices: list[str]) -> str:
    """
    Create a stylized auction message for multiple assets (bulk auction).
    Structure:
    1. Festive header: 🎉 Jona Carbi's Pop Ups 🎉
    2. For each asset (stacked vertically):
        - Asset name hyperlinked (tokenscan.io/asset/{assetname})
        - Pinkish detail box with: Series+Card, Supply, Directory, Minted, Individual Reserve
    3. Total Reserve at the bottom
    Used for /bulk_auction command.
    """
    BOX_WIDTH = 40
    
    # Festive header
    header = "🎉 <b>Jona Carbi's Pop Ups</b> 🎉"
    
    asset_blocks = []
    valid_reserve_prices = []
    
    for i, asset_data in enumerate(all_asset_data):
        # Skip assets with errors
        if 'error' in asset_data:
            continue
        
        # Get the corresponding reserve price for this asset
        individual_reserve = reserve_prices[i] if i < len(reserve_prices) else "Unknown"
        valid_reserve_prices.append(individual_reserve)
            
        name = asset_data.get('name', 'Unknown')
        display_name = name if len(name) <= 25 else name[:22] + "..."
        url_encoded_name = name.replace(" ", "%20")
        
        # Hyperlinked asset name
        asset_name_link = f"🔗 <a href=\"https://tokenscan.io/asset/{url_encoded_name}\"><b>{display_name}</b></a>"
        
        # Detail lines for the pinkish box
        lines_with_html = [
            f"🔢 Series <b>{asset_data.get('series', 'Unknown')}</b>, Card <b>{asset_data.get('card_number', 'Unknown')}</b>",
            f"🔢 Supply: <b>{asset_data.get('supply', 'Unknown')}</b>",
            f"📁 Directory: <b>{asset_data.get('directory', 'Unknown')}</b>",
            f"📅 Minted: <b>{asset_data.get('mint_date', 'Unknown')}</b>",
            f"💰 Reserve: <b>{individual_reserve}</b>"
        ]
        
        # Pad lines to consistent width for the box appearance
        padded_lines = []
        for line_html in lines_with_html:
            # Calculate visual length (without HTML tags)
            clean_text = re.sub(r'<[^>]+>', '', line_html)
            padding_right_for_line = max(0, BOX_WIDTH - len(clean_text))
            padded_lines.append(line_html + " " * padding_right_for_line)
        
        pre_block_content = "\n".join(padded_lines)
        
        # Create the asset block: hyperlinked name + pinkish detail box
        asset_block = f"{asset_name_link}\n<pre><code>\n{pre_block_content}\n</code></pre>"
        asset_blocks.append(asset_block)
    
    # Calculate total reserve for each currency type
    currency_totals = {}
    
    if valid_reserve_prices:
        for price in valid_reserve_prices:
            try:
                price_str = price.strip()
                
                # Detect currency type and extract numeric value
                currency = None
                numbers = re.findall(r'[\d.,]+', price_str)
                
                if not numbers:
                    continue
                    
                # Clean up the number (remove commas)
                numeric_value = float(numbers[0].replace(',', ''))
                
                # Detect currency
                if '$' in price_str or 'USD' in price_str.upper() or 'DOLLAR' in price_str.upper():
                    currency = 'USD'
                elif 'BTC' in price_str.upper() or '₿' in price_str:
                    currency = 'BTC'
                elif 'ETH' in price_str.upper() or 'Ξ' in price_str:
                    currency = 'ETH'
                elif 'XCP' in price_str.upper():
                    currency = 'XCP'
                elif 'EUR' in price_str.upper() or '€' in price_str:
                    currency = 'EUR'
                elif 'GBP' in price_str.upper() or '£' in price_str:
                    currency = 'GBP'
                else:
                    # If no currency symbol found, try to infer from context
                    if any(char.isalpha() for char in price_str):
                        # Extract letters as potential currency
                        currency_match = re.search(r'[A-Za-z]+', price_str)
                        if currency_match:
                            currency = currency_match.group().upper()
                    else:
                        currency = 'UNKNOWN'
                
                # Add to totals
                if currency:
                    if currency in currency_totals:
                        currency_totals[currency] += numeric_value
                    else:
                        currency_totals[currency] = numeric_value
                        
            except (ValueError, IndexError):
                continue  # Skip invalid prices
    
    # Format the total reserve text
    if not currency_totals:
        total_reserve_text = "Total Reserve: <b>No valid prices</b>"
    elif len(currency_totals) == 1:
        # Single currency
        currency, total = next(iter(currency_totals.items()))
        if currency == 'USD':
            total_reserve_text = f"💎 <b>Total Reserve: ${total:.2f}</b>"
        elif currency == 'BTC':
            total_reserve_text = f"💎 <b>Total Reserve: {total:.6f} BTC</b>"
        elif currency == 'ETH':
            total_reserve_text = f"💎 <b>Total Reserve: {total:.4f} ETH</b>"
        else:
            total_reserve_text = f"💎 <b>Total Reserve: {total:.3f} {currency}</b>"
    else:
        # Multiple currencies
        total_lines = []
        for currency, total in sorted(currency_totals.items()):
            if currency == 'USD':
                total_lines.append(f"${total:.2f}")
            elif currency == 'BTC':
                total_lines.append(f"{total:.6f} BTC")
            elif currency == 'ETH':
                total_lines.append(f"{total:.4f} ETH")
            else:
                total_lines.append(f"{total:.3f} {currency}")
        
        total_reserve_text = f"💎 <b>Total Reserve:</b>\n" + "\n".join([f"   • <b>{line}</b>" for line in total_lines])
    
    # Create total reserve section
    total_section = f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n{total_reserve_text}"
    
    # Combine header with all asset blocks and total, separated by double newlines
    if asset_blocks:
        return header + "\n\n" + "\n\n".join(asset_blocks) + total_section
    else:
        return header + "\n\n❌ <b>No valid assets found</b>"
