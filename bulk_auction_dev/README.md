# 🎭 Pepe Auctions Bot

A private Telegram bot for creating stylized NFT auction cards with animated GIF carousels.

## ✨ Features

- 🔒 **Private Bot** - Only responds to the authorized chat ID you configure
- 🎨 **Single Asset Auctions** - Create auction cards for individual NFTs
- 📦 **Bulk Asset Auctions** - Create auction cards for multiple NFTs
- 💰 **Individual Reserve Prices** - Set different prices for each asset
- 🎠 **Animated GIF Carousels** - Horizontally scrolling image galleries
- ⚡ **Speed Optimized** - Fast scraping and processing
- 🛡️ **Complete Authorization** - All commands and states protected

## 🚀 Quick Start

### Option 1: One-Click Startup (Recommended)

**macOS/Linux:**
```bash
./start_bot.sh
```

**Windows:**
```cmd
start_bot.bat
```

### Option 2: Manual Setup

1. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Bot Token:**
   - Copy `.env.example` to `.env`
   - Get bot token from @BotFather on Telegram
   - Update `BOT_TOKEN` in `.env` file

3. **Test Bot Connection:**
   ```bash
   python3 test_token.py
   ```

4. **Start the Bot:**
   ```bash
   python3 main.py
   ```

## ⚙️ Configuration

### Environment Variables (.env)

```env
# Telegram Bot Token (get from @BotFather)
BOT_TOKEN=your_bot_token_here

# Private Mode - Only allow specific chat ID
ALLOWED_CHAT_ID=123456789
```

### Getting a Bot Token

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` or `/mybots`
3. Follow the instructions to create/manage your bot
4. Copy the bot token and add it to your `.env` file

## 🎮 Bot Commands

### For Authorized Users

- `/start` - Welcome message and bot info
- `/help` - Show available commands  
- `/auction` - Create single asset auction card
- `/bulk_auction` - Create bulk auction card (multiple assets)

### For Unauthorized Users

- All commands return: "🚫 Access Denied - This bot is private"

## 🔄 Usage Flow

### Single Asset Auction
1. Send `/auction`
2. Enter asset name (e.g., "RAREPEPE")
3. Enter reserve price (e.g., "0.15 BTC")
4. Receive stylized auction card

### Bulk Asset Auction
1. Send `/bulk_auction`
2. Enter asset names separated by commas (e.g., "RAREPEPE, HOMERDANK")
3. Enter individual reserve prices separated by commas (e.g., "0.15 BTC, $50")
4. Receive animated GIF carousel + auction cards with total reserve

## 🛠️ Technical Details

### Dependencies
- `aiogram` - Telegram Bot API
- `selenium` - Web scraping (pepe.wtf)
- `webdriver-manager` - Chrome WebDriver management
- `Pillow` - Image processing and GIF creation
- `aiohttp` - Async HTTP requests
- `python-dotenv` - Environment variable management

### Architecture
- **main.py** - Bot handlers and main logic
- **pepe_scraper.py** - Web scraping functionality
- **data_fetcher.py** - Async data fetching
- **enhanced_message_renderer.py** - Message formatting
- **animated_gif_creator.py** - GIF generation
- **config.py** - Configuration and environment setup

### Performance Features
- Async/await throughout for non-blocking operations
- Lazy imports to prevent startup delays
- Optimized Selenium with minimal delays
- Compressed GIF generation with size limits
- Fallback mechanisms for reliability

## 🔧 Troubleshooting

### Bot Won't Start
1. Check if Python 3 is installed: `python3 --version`
2. Verify bot token is correct in `.env` file
3. Test token: `python3 test_token.py`
4. Check internet connection

### "Unauthorized" Error
- Bot token is invalid or expired
- Get new token from @BotFather
- Update `.env` file with new token

### Selenium Issues
- Chrome browser required for web scraping
- WebDriver auto-downloads on first run
- Check internet connection for driver download

### GIF Creation Fails
- Falls back to static image collage
- Usually due to image download issues or size limits
- Bot continues to work with static images

## 📝 File Structure

```
bulk_auction_dev/
├── main.py                    # Main bot logic
├── config.py                  # Configuration
├── pepe_scraper.py           # Web scraping
├── data_fetcher.py           # Async data fetching
├── enhanced_message_renderer.py # Message formatting
├── animated_gif_creator.py   # GIF creation
├── requirements.txt          # Python dependencies
├── test_token.py            # Token testing utility
├── start_bot.sh             # Unix startup script
├── start_bot.bat            # Windows startup script
├── .env                     # Environment variables
└── README.md               # This file
```

## 🔒 Security

- **Private Mode**: Only responds to the authorized chat ID you configure
- **Access Control**: Every handler checks authorization
- **State Protection**: Conversation states cleared for unauthorized users
- **Token Security**: Bot token stored in `.env` file (not in code)

## 🎉 Success!

Your bot is now ready to create amazing NFT auction cards! 

**Test it:**
1. Send `/start` to your bot on Telegram
2. Try `/auction` with "RAREPEPE"
3. Try `/bulk_auction` with "RAREPEPE, HOMERDANK"

Enjoy your private NFT auction bot! 🚀
