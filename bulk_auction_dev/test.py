import os
from dotenv import load_dotenv

print("Hello from test.py")
load_dotenv()
token = os.getenv("BOT_TOKEN")
print("BOT_TOKEN:", "SET" if token else "NOT SET")
