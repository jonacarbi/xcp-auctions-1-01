#!/usr/bin/env python3
"""
Quick bot token tester
Run this after updating your .env file with the new token
"""

import asyncio
from config import BOT_TOKEN
from aiogram import Bot

async def test_token():
    print("🔍 Testing bot token...")
    print(f"Token (masked): {BOT_TOKEN[:10]}...{BOT_TOKEN[-4:] if BOT_TOKEN else 'NONE'}")
    
    if not BOT_TOKEN:
        print("❌ No BOT_TOKEN found in .env file!")
        return False
    
    try:
        bot = Bot(token=BOT_TOKEN)
        me = await bot.get_me()
        print(f"✅ Token is VALID!")
        print(f"   Bot name: {me.first_name}")
        print(f"   Username: @{me.username}")
        print(f"   Bot ID: {me.id}")
        await bot.session.close()
        return True
    except Exception as e:
        print(f"❌ Token is INVALID: {e}")
        print("\n🔧 To fix:")
        print("1. Go to @BotFather on Telegram")
        print("2. Send: /mybots")
        print("3. Select your bot")
        print("4. Choose 'API Token'")
        print("5. Revoke current token (generates new one)")
        print("6. Update BOT_TOKEN in .env file")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_token())
    if success:
        print("\n🚀 Ready to run: python3 main.py")
    else:
        print("\n⚠️  Fix the token first, then try again")
