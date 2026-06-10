"""
config.py

This module loads environment variables and provides configuration constants for the bot.
It uses python-dotenv to load variables from a .env file if present.
See README.md for usage and required variables.

No changes to the original working logic have been made. Only documentation and comments were added for clarity and future maintainability.
"""
# config.py
import os
from dotenv import load_dotenv

print("[DEBUG] Loading .env file with load_dotenv()...")
load_dotenv()
import os as _os
print(f"[DEBUG] Current working directory: {_os.getcwd()}")
print(f"[DEBUG] Environment variables: BOT_TOKEN={'SET' if _os.getenv('BOT_TOKEN') else 'NOT SET'}")

BOT_TOKEN = os.getenv("BOT_TOKEN")
if BOT_TOKEN:
    print(f"[DEBUG] BOT_TOKEN loaded (masked): {BOT_TOKEN[:8]}...{BOT_TOKEN[-4:]}")
else:
    print("[ERROR] BOT_TOKEN not found in environment after load_dotenv()!")

# Private access - only allow specific chat ID
ALLOWED_CHAT_ID = os.getenv("ALLOWED_CHAT_ID")
if ALLOWED_CHAT_ID:
    try:
        ALLOWED_CHAT_ID = int(ALLOWED_CHAT_ID)
        print(f"[DEBUG] Private mode enabled for chat ID: {ALLOWED_CHAT_ID}")
    except ValueError:
        print("[ERROR] ALLOWED_CHAT_ID must be a number!")
        ALLOWED_CHAT_ID = None
else:
    print("[DEBUG] No ALLOWED_CHAT_ID set - bot will be public")