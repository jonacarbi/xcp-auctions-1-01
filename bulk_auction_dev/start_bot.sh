#!/bin/bash

# 🤖 Pepe Auctions Bot - Quick Startup Script
# Author: Jona Carbi
# Description: One-click installation and startup for the NFT Auction Bot

echo "🎭 Starting Pepe Auctions Bot..."
echo "=================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python installation
if ! command_exists python3; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  .env file not found!"
    echo "Creating .env template..."
    cat > .env << EOF
# 🔑 Telegram Bot Token (get from @BotFather)
BOT_TOKEN=your_bot_token_here

# 🔒 Private Mode - Only allow specific chat ID
# Your Telegram chat ID
ALLOWED_CHAT_ID=123456789
EOF
    echo "📝 .env file created!"
    echo ""
    echo "🚨 IMPORTANT: You need to update the BOT_TOKEN in .env file!"
    echo "   1. Go to @BotFather on Telegram"
    echo "   2. Get your bot token"
    echo "   3. Replace 'your_bot_token_here' in .env file"
    echo "   4. Run this script again"
    echo ""
    read -p "Press Enter when you've updated the bot token..."
fi

# Check if bot token is set
if grep -q "your_bot_token_here" .env; then
    echo "❌ Bot token not set! Please update BOT_TOKEN in .env file"
    echo "   Edit .env and replace 'your_bot_token_here' with your actual token"
    exit 1
fi

echo "✅ Bot token configured"

# Install required packages if needed
echo ""
echo "📦 Checking Python dependencies..."

# Check if requirements.txt exists
if [ ! -f "requirements.txt" ]; then
    echo "Creating requirements.txt..."
    cat > requirements.txt << EOF
aiogram>=3.4.1
python-dotenv>=1.0.0
selenium>=4.15.0
webdriver-manager>=4.0.1
aiohttp>=3.8.0
Pillow>=10.0.0
EOF
fi

# Install dependencies
echo "Installing dependencies..."
python3 -m pip install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies. Please check your Python installation."
    exit 1
fi

# Test bot token
echo ""
echo "🔍 Testing bot connection..."
python3 test_token.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🚀 Starting Pepe Auctions Bot..."
    echo "   Bot is PRIVATE - only responds to your configured chat ID"
    echo "   Press Ctrl+C to stop the bot"
    echo ""
    echo "=================================="
    
    # Start the bot
    python3 main.py
else
    echo ""
    echo "❌ Bot token test failed. Please check your token in .env file"
    echo "   Go to @BotFather and get a new token if needed"
fi
