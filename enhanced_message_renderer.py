import re

def get_visual_length(text_with_html):
    # Remove HTML tags for length calculation
    clean_text = re.sub(r'<[^>]+>', '', text_with_html)
    return len(clean_text)

# enhanced_message_renderer.py
def create_cypherpunk_auction_message(asset_data: dict, reserve_price: str) -> str:
    """
    Create a professional auction message with Pepe green background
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
    Create a professional auction message with Pepe green background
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