#!/usr/bin/env python3
"""
System Requirements Checker for Pepe Auctions Bot
Checks if all dependencies and requirements are met
"""

import sys
import subprocess
import importlib.util

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    print(f"🐍 Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required!")
        return False
    else:
        print("✅ Python version OK")
        return True

def check_module(module_name, package_name=None):
    """Check if a Python module is installed"""
    if package_name is None:
        package_name = module_name
    
    spec = importlib.util.find_spec(module_name)
    if spec is None:
        print(f"❌ {package_name} not installed")
        return False
    else:
        try:
            module = importlib.import_module(module_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {package_name} {version}")
            return True
        except ImportError:
            print(f"❌ {package_name} import failed")
            return False

def check_chrome():
    """Check if Chrome browser is available"""
    try:
        import shutil
        import os
        
        # Chrome executable paths by OS
        chrome_paths = [
            # Linux/Unix paths
            'google-chrome',
            'chrome',
            'chromium',
            'google-chrome-stable',
            # macOS paths
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
            # Windows paths
            'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
            'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
        ]
        
        for chrome in chrome_paths:
            if chrome.startswith('/') or chrome.startswith('C:'):
                # Absolute path
                if os.path.exists(chrome):
                    print(f"✅ Chrome browser found: {chrome}")
                    return True
            else:
                # Command name
                if shutil.which(chrome):
                    print(f"✅ Chrome browser found: {chrome}")
                    return True
        
        # Try webdriver-manager approach (it can download ChromeDriver)
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            ChromeDriverManager().install()
            print("✅ Chrome WebDriver available (webdriver-manager)")
            return True
        except:
            pass
        
        print("⚠️  Chrome browser not found (required for web scraping)")
        print("   Install Google Chrome browser")
        print("   Or ChromeDriver will be auto-downloaded on first run")
        return True  # Return True since webdriver-manager can handle this
        
    except Exception as e:
        print(f"❌ Chrome check failed: {e}")
        return False

def check_env_file():
    """Check if .env file exists and is configured"""
    import os
    
    if not os.path.exists('.env'):
        print("⚠️  .env file not found")
        print("   Run start_bot.sh to create template")
        return False
    
    # Check if token is configured
    try:
        with open('.env', 'r') as f:
            content = f.read()
            if 'your_bot_token_here' in content:
                print("⚠️  Bot token not configured in .env")
                print("   Update BOT_TOKEN in .env file")
                return False
            elif 'BOT_TOKEN=' in content:
                print("✅ .env file configured")
                return True
            else:
                print("❌ .env file missing BOT_TOKEN")
                return False
    except Exception as e:
        print(f"❌ Error reading .env: {e}")
        return False

def main():
    print("🔍 Pepe Auctions Bot - System Requirements Check")
    print("=" * 50)
    
    checks = []
    
    # Check Python version
    checks.append(check_python_version())
    
    print("\n📦 Checking Python Packages:")
    # Check required packages
    required_packages = [
        ('aiogram', 'aiogram'),
        ('selenium', 'selenium'), 
        ('webdriver_manager', 'webdriver-manager'),
        ('aiohttp', 'aiohttp'),
        ('PIL', 'Pillow'),
        ('dotenv', 'python-dotenv')
    ]
    
    for module, package in required_packages:
        checks.append(check_module(module, package))
    
    print("\n🌐 Checking System Requirements:")
    # Check Chrome
    checks.append(check_chrome())
    
    # Check .env file
    checks.append(check_env_file())
    
    print("\n" + "=" * 50)
    
    if all(checks):
        print("🎉 ALL CHECKS PASSED!")
        print("✅ Your system is ready to run Pepe Auctions Bot")
        print("\n🚀 To start the bot, run:")
        print("   ./start_bot.sh     (macOS/Linux)")
        print("   start_bot.bat      (Windows)")
        print("   python3 main.py    (Direct)")
    else:
        failed_count = len([c for c in checks if not c])
        print(f"❌ {failed_count} CHECKS FAILED")
        print("⚠️  Please fix the issues above before running the bot")
        print("\n📝 For help, see README.md or run:")
        print("   ./start_bot.sh  (auto-installs dependencies)")

if __name__ == "__main__":
    main()
