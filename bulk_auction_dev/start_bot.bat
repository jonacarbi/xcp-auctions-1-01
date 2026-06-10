@echo off
REM 🤖 Pepe Auctions Bot - Quick Startup Script (Windows)
REM Author: Jona Carbi
REM Description: One-click installation and startup for the NFT Auction Bot

echo 🎭 Starting Pepe Auctions Bot...
echo ==================================

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH. Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found

REM Check if .env file exists
if not exist ".env" (
    echo.
    echo ⚠️  .env file not found!
    echo Creating .env template...
    (
        echo # 🔑 Telegram Bot Token ^(get from @BotFather^)
        echo BOT_TOKEN=your_bot_token_here
        echo.
        echo # 🔒 Private Mode - Only allow specific chat ID
        echo # Your Telegram chat ID
        echo ALLOWED_CHAT_ID=123456789
    ) > .env
    echo 📝 .env file created!
    echo.
    echo 🚨 IMPORTANT: You need to update the BOT_TOKEN in .env file!
    echo    1. Go to @BotFather on Telegram
    echo    2. Get your bot token
    echo    3. Replace 'your_bot_token_here' in .env file
    echo    4. Run this script again
    echo.
    pause
    exit /b 1
)

REM Check if bot token is set
findstr /c:"your_bot_token_here" .env >nul
if not errorlevel 1 (
    echo ❌ Bot token not set! Please update BOT_TOKEN in .env file
    echo    Edit .env and replace 'your_bot_token_here' with your actual token
    pause
    exit /b 1
)

echo ✅ Bot token configured

REM Install dependencies
echo.
echo 📦 Installing Python dependencies...
python -m pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo ❌ Failed to install dependencies. Please check your Python installation.
    pause
    exit /b 1
)

echo ✅ Dependencies installed successfully

REM Test bot token
echo.
echo 🔍 Testing bot connection...
python test_token.py

if errorlevel 1 (
    echo.
    echo ❌ Bot token test failed. Please check your token in .env file
    echo    Go to @BotFather and get a new token if needed
    pause
    exit /b 1
)

echo.
echo 🚀 Starting Pepe Auctions Bot...
echo    Bot is PRIVATE - only responds to your configured chat ID
echo    Press Ctrl+C to stop the bot
echo.
echo ==================================

REM Start the bot
python main.py

pause
