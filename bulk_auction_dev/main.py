
print("[DEBUG] main.py is executing (top of file)")
# Ensure .env and BOT_TOKEN are loaded before anything else
from config import BOT_TOKEN, ALLOWED_CHAT_ID

import asyncio
import logging
import re # Added import re
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, FSInputFile
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
# Import data_fetcher and enhanced_message_renderer lazily to avoid selenium initialization at import time
# from data_fetcher import fetch_asset_data, fetch_multiple_asset_data # Added fetch_multiple_asset_data
# from enhanced_message_renderer import create_enhanced_auction_message, create_bulk_auction_message # Added create_bulk_auction_message
import os
import aiohttp
import io


# Configure logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s %(levelname)s %(name)s %(message)s')
print("[DEBUG] Logging set to DEBUG level.")

# Access control function
def is_authorized_user(user_id: int) -> bool:
    """Check if user is authorized to use the bot"""
    if ALLOWED_CHAT_ID is None:
        # If no specific chat ID is set, allow everyone (public mode)
        return True
    return user_id == ALLOWED_CHAT_ID

async def unauthorized_message(message: Message) -> None:
    """Send message to unauthorized users"""
    await message.answer("🚫 <b>Access Denied</b>\n\nThis bot is private and only available to authorized users.", parse_mode="HTML")

# Simple authorization check function
async def check_authorization(message: Message) -> bool:
    """Check if user is authorized and send denial message if not"""
    user_id = message.from_user.id
    
    if not is_authorized_user(user_id):
        logging.warning(f"BLOCKED: Unauthorized user {user_id} (@{message.from_user.username}) tried to access bot")
        await unauthorized_message(message)
        return False
    
    logging.debug(f"AUTHORIZED: User {user_id} access granted")
    return True

# Define states for conversation
class AuctionStates(StatesGroup):
    waiting_for_asset_name = State()
    waiting_for_reserve_price = State()
    waiting_for_bulk_asset_names = State()

async def download_image(url: str) -> bytes:
    """Download image from URL"""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.read()


async def main() -> None:
    """Main function to start the bot"""
    print("[DEBUG] Entered main() - initializing bot and dispatcher...")
    if not BOT_TOKEN or BOT_TOKEN.strip() == "":
        print("[ERROR] BOT_TOKEN is missing or empty! Please set it in your .env file or environment variables.")
        import sys
        sys.exit(1)
    
    print("[DEBUG] Creating Bot instance...")
    # Initialize bot and dispatcher with proper intents
    bot = Bot(token=BOT_TOKEN)
    print("[DEBUG] Bot instance created successfully")
    
    print("[DEBUG] Creating Dispatcher instance...")
    dp = Dispatcher()
    print("[DEBUG] Dispatcher instance created successfully")
    print("[DEBUG] About to register /start handler...")

    @dp.message(Command("start"))
    async def command_start_handler(message: Message) -> None:
        """Handler for /start command"""
        if not await check_authorization(message):
            return
            
        logging.info(f"User {message.from_user.id} started the bot")
        await message.answer("🎭 Welcome to the NFT Auction Bot! 🎭\n\n" \
                            "Use /auction to create a new auction card.\n" \
                            "Use /help for more information.")

    @dp.message(Command("help"))
    async def command_help_handler(message: Message) -> None:
        """Handler for /help command"""
        if not await check_authorization(message):
            return
        await message.answer("🤖 <b>NFT Auction Bot Help</b>\n\n" \
                            "Commands:\n" \
                            "/auction - Create a new lot (single asset)\n" \
                            "/bulk_auction - Create a new lot (multiple assets)\n" \
                            "/start - Start the bot\n" \
                            "/help - Show this help message\n\n" \
                            "How to use:\n" \
                            "1. Type /auction or /bulk_auction\n" \
                            "2. Enter the asset name(s) (e.g., RAREPEPE or RAREPEPE,HOMERDANK)\n" \
                            "3. Enter the reserve price\n" \
                            "4. Get your stylized auction card!", parse_mode="HTML")
    
    print("[DEBUG] /start handler registered successfully")
    print("[DEBUG] About to register /auction handler...")

    @dp.message(Command("auction"))
    async def command_auction_handler(message: Message, state: FSMContext) -> None:
        """Handler for /auction command - starts the auction creation process"""
        if not await check_authorization(message):
            return
            
        logging.info(f"User {message.from_user.id} initiated auction creation")
        await message.answer("🎨 <b>Creating New Lot</b>\n\n" \
                            "Please enter the <b>asset name</b> (e.g., RAREPEPE):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_asset_name)

    @dp.message(Command("bulk_auction")) # New command handler
    async def command_bulk_auction_handler(message: Message, state: FSMContext) -> None:
        """Handler for /bulk_auction command - starts the bulk auction creation process"""
        if not await check_authorization(message):
            return
            
        logging.info(f"User {message.from_user.id} initiated bulk auction creation")
        await message.answer("🎨 <b>Creating New Bulk Lot</b>\n\n" \
                            "Please enter the <b>asset names</b>, separated by commas or newlines (e.g., RAREPEPE, HOMERDANK):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_bulk_asset_names)

    @dp.message(StateFilter(AuctionStates.waiting_for_asset_name))
    async def process_asset_name(message: Message, state: FSMContext) -> None:
        """Process received asset name and ask for reserve price"""
        if not await check_authorization(message):
            await state.clear()
            return
        asset_name = message.text.strip()
        if not asset_name:
            await message.answer("❌ Please enter a valid asset name.")
            return
            
        logging.info(f"User {message.from_user.id} provided asset name: {asset_name}")
        await state.update_data(asset_name=asset_name)
        await message.answer(f"💰 <b>Asset: {asset_name}</b>\n\n" \
                            f"Please enter the <b>reserve price</b> (e.g., 0.15 BTC):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_reserve_price)

    @dp.message(StateFilter(AuctionStates.waiting_for_bulk_asset_names)) # New state handler
    async def process_bulk_asset_names(message: Message, state: FSMContext) -> None:
        """Process received bulk asset names and ask for reserve price"""
        if not await check_authorization(message):
            await state.clear()
            return
        asset_names_raw = message.text.strip()
        if not asset_names_raw:
            await message.answer("❌ Please enter valid asset names.")
            return
        
        # Split by comma or newline and clean up names
        asset_names = [name.strip() for name in re.split(r'[,\n]+', asset_names_raw) if name.strip()] # Corrected line
        print(f"[DEBUG] After splitting, asset_names: {asset_names} (type: {type(asset_names)})")
        for idx, name in enumerate(asset_names):
            print(f"[DEBUG] asset_names[{idx}]: '{name}' (len: {len(name)})")
        
        if not asset_names:
            await message.answer("❌ No valid asset names found. Please try again.")
            return

        logging.info(f"User {message.from_user.id} provided bulk asset names: {asset_names}")
        await state.update_data(asset_names=asset_names) # Store as a list
        await message.answer(f"💰 <b>Assets: {', '.join(asset_names)}</b>\n\n" \
                            f"Please enter the <b>reserve price</b> (e.g., 0.15 BTC):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_reserve_price)

    @dp.message(StateFilter(AuctionStates.waiting_for_reserve_price))
    async def process_reserve_price(message: Message, state: FSMContext) -> None:
        """Process reserve price, fetch data, and generate auction message"""
        if not await check_authorization(message):
            await state.clear()
            return
        user_data = await state.get_data()
        reserve_price = message.text.strip()
        
        if not reserve_price:
            await message.answer("❌ Please enter a valid reserve price.")
            return
        
        # Determine if it's a single or bulk auction
        is_bulk_auction = 'asset_names' in user_data
        
        print(f"[DEBUG] user_data keys: {list(user_data.keys())}")
        print(f"[DEBUG] is_bulk_auction: {is_bulk_auction}")
        
        if is_bulk_auction:
            asset_names = user_data['asset_names']
            print(f"[DEBUG] BULK MODE: asset_names = {asset_names} (type: {type(asset_names)})")
            
            # Parse individual reserve prices (comma-separated)
            reserve_prices = [price.strip() for price in reserve_price.split(',')]
            print(f"[DEBUG] BULK MODE: reserve_prices = {reserve_prices} (count: {len(reserve_prices)})")
            
            # Validate that price count matches asset count
            if len(reserve_prices) != len(asset_names):
                await message.answer(
                    f"❌ <b>Price Count Mismatch!</b>\n\n"
                    f"You provided <b>{len(asset_names)} assets</b> but <b>{len(reserve_prices)} prices</b>.\n\n"
                    f"📝 <b>Please provide reserve prices for each asset (comma-separated):</b>\n"
                    f"Assets: {', '.join(asset_names)}\n"
                    f"Example: <code>0.1 BTC, 0.05 BTC, 0.2 BTC</code>",
                    parse_mode="HTML"
                )
                return
            
            logging.info(f"User {message.from_user.id} provided individual reserve prices: {reserve_prices} for bulk assets: {asset_names}")
        else:
            asset_name = user_data['asset_name']
            print(f"[DEBUG] SINGLE MODE: asset_name = '{asset_name}' (type: {type(asset_name)})")
            logging.info(f"User {message.from_user.id} provided reserve price: {reserve_price} for asset: {asset_name}")
        
        try:
            # Show processing message
            processing_msg = await message.answer("⏳ <b>Processing...</b>\nFetching asset data from pepe.wtf", 
                                                parse_mode="HTML")

            if is_bulk_auction:
                # Import lazily to avoid selenium initialization at startup
                print("[DEBUG] About to import data_fetcher...")
                from data_fetcher import fetch_multiple_asset_data
                print("[DEBUG] data_fetcher imported successfully")
                print("[DEBUG] About to import enhanced_message_renderer...")
                from enhanced_message_renderer import create_bulk_auction_message
                print("[DEBUG] enhanced_message_renderer imported successfully")
                
                logging.info(f"[BULK] Fetching asset data for: {asset_names}")
                print(f"[DEBUG] About to call fetch_multiple_asset_data with asset_names: {asset_names} (type: {type(asset_names)})")
                for idx, name in enumerate(asset_names):
                    print(f"[DEBUG] asset_names[{idx}]: '{name}' (len: {len(name)})")
                all_asset_data = await fetch_multiple_asset_data(asset_names)
                logging.info(f"[BULK] fetch_multiple_asset_data returned: {all_asset_data}")
                if not all_asset_data:
                    logging.error("[BULK] No valid asset data could be fetched for the bulk auction.")
                    raise Exception("No valid asset data could be fetched for the bulk auction.")
                # Log errors for each asset
                for idx, asset in enumerate(all_asset_data):
                    if 'error' in asset:
                        logging.error(f"[BULK] Error for asset {asset.get('name', f'#{idx}')}: {asset['error']}")
                await processing_msg.edit_text("🎨 <b>Processing...</b>\nCreating animated scrolling carousel", parse_mode="HTML")

                # --- Try animated GIF first, fallback to media group ---
                media_urls = [a.get('image_url') for a in all_asset_data if a.get('image_url') and 'placeholder' not in a.get('image_url').lower()]
                logging.info(f"[BULK] Media URLs: {media_urls}")
                
                gif_success = False
                gif_path = None
                
                # Try to create animated GIF
                if media_urls and len(media_urls) >= 2:  # Only try GIF with 2+ images
                    try:
                        # Import the animated GIF creator
                        print("[DEBUG] About to import animated_gif_creator...")
                        from animated_gif_creator import create_bulk_auction_gif
                        print("[DEBUG] animated_gif_creator imported successfully")
                        
                        # Create unique filename for this user's GIF
                        gif_filename = f"bulk_auction_{message.from_user.id}_{hash(''.join(asset_names)) % 10000}.gif"
                        gif_path = gif_filename
                        
                        logging.info(f"[BULK] Attempting to create animated GIF with {len(media_urls)} images")
                        await processing_msg.edit_text("🎬 <b>Processing...</b>\nGenerating animated carousel...", parse_mode="HTML")
                        
                        # Create the animated GIF
                        await create_bulk_auction_gif(media_urls, gif_path)
                        
                        # Check file size before sending (Telegram has a 50MB limit, but we want much smaller for reliable upload)
                        file_size = os.path.getsize(gif_path)
                        max_size = 5 * 1024 * 1024  # 5MB limit for guaranteed fast upload

                        if file_size > max_size:
                            logging.warning(f"[BULK] GIF file too large ({file_size:,} bytes > {max_size:,} bytes), falling back to media group")
                            raise Exception(f"GIF file too large: {file_size:,} bytes")
                        
                        logging.info(f"[BULK] GIF file size: {file_size:,} bytes - proceeding with upload")
                        
                        # Send the animated GIF with extended timeout
                        await message.answer_animation(
                            animation=FSInputFile(gif_path),
                            request_timeout=120  # 2 minutes timeout for large GIF uploads
                        )
                        logging.info(f"[BULK] Successfully sent animated GIF: {gif_path}")
                        gif_success = True
                        
                    except Exception as e:
                        import traceback
                        error_details = traceback.format_exc()
                        logging.error(f"[BULK] Animated GIF creation failed: {e}")
                        logging.error(f"[BULK] Full error traceback: {error_details}")
                        print(f"[DEBUG] GIF Creation Error: {e}")
                        print(f"[DEBUG] Error type: {type(e).__name__}")
                        gif_success = False
                
                # Fallback to media group if GIF failed or not enough images
                if not gif_success and media_urls:
                    try:
                        logging.info(f"[BULK] Falling back to media group with {len(media_urls)} images")
                        await processing_msg.edit_text("📸 <b>Processing...</b>\nCreating image gallery...", parse_mode="HTML")
                        
                        # Download images for media group
                        media_files = []
                        temp_paths = []
                        for idx, url in enumerate(media_urls):
                            try:
                                image_data = await download_image(url)
                                temp_path = f"temp_{message.from_user.id}_bulk_{idx}.jpg"
                                with open(temp_path, 'wb') as f:
                                    f.write(image_data)
                                media_files.append(FSInputFile(temp_path))
                                temp_paths.append(temp_path)
                                logging.info(f"[BULK] Downloaded image {idx+1}/{len(media_urls)}")
                            except Exception as e:
                                logging.warning(f"[BULK] Could not download image {idx+1}: {e}")
                        
                        if media_files:
                            await message.answer_media_group([{'type': 'photo', 'media': file} for file in media_files])
                            logging.info(f"[BULK] Sent media group with {len(media_files)} images")
                        
                        # Clean up temp files
                        for path in temp_paths:
                            try:
                                os.remove(path)
                                logging.info(f"[BULK] Deleted temp file: {path}")
                            except Exception as e:
                                logging.warning(f"[BULK] Could not delete temp file {path}: {e}")
                                
                    except Exception as e:
                        logging.error(f"[BULK] Media group fallback also failed: {e}")
                        await message.answer("📷 <i>Image gallery unavailable, but auction details below!</i>", parse_mode="HTML")
                
                elif not media_urls:
                    logging.warning("[BULK] No valid image URLs found")
                    await message.answer("📷 <i>No images available for this auction</i>", parse_mode="HTML")
                
                # Clean up GIF file after sending
                if gif_path and os.path.exists(gif_path):
                    try:
                        os.remove(gif_path)
                        logging.info(f"[BULK] Deleted GIF file: {gif_path}")
                    except Exception as e:
                        logging.warning(f"[BULK] Could not delete GIF file {gif_path}: {e}")

                # --- Use enhanced_message_renderer for correct message structure ---
                auction_message = create_bulk_auction_message(all_asset_data, reserve_prices)
                logging.info(f"[BULK] Final auction message: {auction_message}")
                await message.answer(auction_message, parse_mode="HTML")

            else:
                # Check if user accidentally used /auction for multiple assets
                if ',' in asset_name or '\n' in asset_name:
                    parsed_assets = [name.strip() for name in re.split(r'[,\n]+', asset_name.strip()) if name.strip()]
                    if len(parsed_assets) > 1:
                        await processing_msg.edit_text(
                            f"⚠️ <b>Multiple Assets Detected!</b>\n\n"
                            f"You provided {len(parsed_assets)} assets but used <code>/auction</code>.\n\n"
                            f"🔄 <b>Please use <code>/bulk_auction</code> instead for multiple assets:</b>\n"
                            f"1. Type <code>/bulk_auction</code>\n"
                            f"2. Enter your assets: <code>{asset_name}</code>\n"
                            f"3. Enter reserve price: <code>{reserve_price}</code>\n\n"
                            f"<i>Assets detected: {', '.join(parsed_assets)}</i>",
                            parse_mode="HTML"
                        )
                        return
                
                # Import lazily to avoid selenium initialization at startup
                print("[DEBUG] About to import data_fetcher (single)...")
                from data_fetcher import fetch_asset_data
                print("[DEBUG] data_fetcher imported successfully (single)")
                print("[DEBUG] About to import enhanced_message_renderer (single)...")
                from enhanced_message_renderer import create_enhanced_auction_message
                print("[DEBUG] enhanced_message_renderer imported successfully (single)")
                
                asset_data = await fetch_asset_data(asset_name)
                logging.info(f"Fetched asset data: {asset_data}")
                await processing_msg.edit_text("🎨 <b>Processing...</b>\nCreating stylized auction card", parse_mode="HTML")
                auction_message = create_enhanced_auction_message(asset_data, reserve_price)
                logging.info("Auction message created successfully")
                image_url = asset_data.get('image_url', '')
                if image_url and 'placeholder' not in image_url.lower():
                    try:
                        image_data = await download_image(image_url)
                        temp_image_path = f"temp_{message.from_user.id}_{asset_name}.jpg"
                        with open(temp_image_path, 'wb') as f:
                            f.write(image_data)
                        await message.answer_photo(
                            FSInputFile(temp_image_path),
                            caption=auction_message,
                            parse_mode="HTML"
                        )
                        try:
                            os.remove(temp_image_path)
                        except:
                            pass
                    except Exception as img_error:
                        logging.warning(f"Could not send image: {img_error}")
                        await message.answer("🖼️ <b>Asset Image</b>\n" \
                                            f"<a href='{image_url}'>View Image</a>\n\n" \
                                            f"{auction_message}",
                                            parse_mode="HTML")
                else:
                    await message.answer(auction_message, parse_mode="HTML")
            await state.clear()
            try:
                await processing_msg.delete()
            except:
                pass
        except Exception as e:
            logging.error(f"Error processing auction: {str(e)}")
            error_message_text = f"❌ <b>Error</b>\nCould not process auction: {str(e)}\n\n"
            if is_bulk_auction:
                error_message_text += "Please check the asset names and try again."
            else:
                error_message_text += f"Please make sure '{asset_name}' is a valid asset on pepe.wtf"
            await message.answer(error_message_text, parse_mode="HTML")
            await state.clear()
    
    # Add a default handler for unhandled messages
    @dp.message()
    async def echo_handler(message: Message) -> None:
        """Handler for unhandled messages"""
        if not await check_authorization(message):
            return
        logging.info(f"Unhandled message from user {message.from_user.id}: {message.text}")
        await message.answer("🤖 <b>I don't understand this command.</b>\n\n" \
                            "Use /auction to create an auction card\n" \
                            "Use /help for more information", 
                            parse_mode="HTML")

    print("[DEBUG] All handlers registered successfully")
    print("[DEBUG] Testing bot connection...")
    
    try:
        # Test bot connection
        bot_info = await bot.get_me()
        print(f"[DEBUG] Bot connected successfully: @{bot_info.username}")
    except Exception as e:
        print(f"[ERROR] Failed to connect to bot: {e}")
        return
    
    print("[DEBUG] Starting bot polling...")
    logging.info("Starting bot polling...\n")
    try:
        await dp.start_polling(bot)
        print("[DEBUG] Bot polling has ended (this should not normally print unless the bot stops)")
    except Exception as e:
        print(f"[ERROR] Bot polling failed: {e}")
        if "Unauthorized" in str(e):
            print("[ERROR] Bot token is invalid or expired. Please:")
            print("[ERROR] 1. Go to @BotFather on Telegram")
            print("[ERROR] 2. Check if your bot token is still valid")
            print("[ERROR] 3. Generate a new token if needed")
            print("[ERROR] 4. Update the BOT_TOKEN in your .env file")
        raise

if __name__ == "__main__":
    print("[DEBUG] __main__ block executing. About to run asyncio.run(main())...")
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"[ERROR] Exception in main(): {e}")
        import traceback
        traceback.print_exc()