# main.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, FSInputFile
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from config import BOT_TOKEN
from data_fetcher import fetch_asset_data
from enhanced_message_renderer import create_enhanced_auction_message
import os
import aiohttp
import io

# Configure logging
logging.basicConfig(level=logging.INFO)

# Define states for conversation
class AuctionStates(StatesGroup):
    waiting_for_asset_name = State()
    waiting_for_reserve_price = State()

async def download_image(url: str) -> bytes:
    """Download image from URL"""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.read()

async def main() -> None:
    """Main function to start the bot"""
    # Initialize bot and dispatcher with proper intents
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    @dp.message(Command("start"))
    async def command_start_handler(message: Message) -> None:
        """Handler for /start command"""
        logging.info(f"User {message.from_user.id} started the bot")
        await message.answer("🎭 Welcome to the NFT Auction Bot! 🎭\n\n"
                            "Use /auction to create a new auction card.\n"
                            "Use /help for more information.")

    @dp.message(Command("help"))
    async def command_help_handler(message: Message) -> None:
        """Handler for /help command"""
        await message.answer("🤖 <b>NFT Auction Bot Help</b>\n\n"
                            "Commands:\n"
                            "/auction - Create a new lot\n"
                            "/start - Start the bot\n"
                            "/help - Show this help message\n\n"
                            "How to use:\n"
                            "1. Type /auction\n"
                            "2. Enter the asset name (e.g., RAREPEPE)\n"
                            "3. Enter the reserve price\n"
                            "4. Get your stylized auction card!", parse_mode="HTML")

    @dp.message(Command("auction"))
    async def command_auction_handler(message: Message, state: FSMContext) -> None:
        """Handler for /auction command - starts the auction creation process"""
        logging.info(f"User {message.from_user.id} initiated auction creation")
        await message.answer("🎨 <b>Creating New Lot</b>\n\n"
                            "Please enter the <b>asset name</b> (e.g., RAREPEPE):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_asset_name)

    @dp.message(StateFilter(AuctionStates.waiting_for_asset_name))
    async def process_asset_name(message: Message, state: FSMContext) -> None:
        """Process received asset name and ask for reserve price"""
        asset_name = message.text.strip()
        if not asset_name:
            await message.answer("❌ Please enter a valid asset name.")
            return
            
        logging.info(f"User {message.from_user.id} provided asset name: {asset_name}")
        await state.update_data(asset_name=asset_name)
        await message.answer(f"💰 <b>Asset: {asset_name}</b>\n\n"
                            f"Please enter the <b>reserve price</b> (e.g., 0.15 BTC):", 
                            parse_mode="HTML")
        await state.set_state(AuctionStates.waiting_for_reserve_price)

    @dp.message(StateFilter(AuctionStates.waiting_for_reserve_price))
    async def process_reserve_price(message: Message, state: FSMContext) -> None:
        """Process reserve price, fetch data, and generate auction message"""
        user_data = await state.get_data()
        asset_name = user_data['asset_name']
        reserve_price = message.text.strip()
        
        if not reserve_price:
            await message.answer("❌ Please enter a valid reserve price.")
            return
        
        logging.info(f"User {message.from_user.id} provided reserve price: {reserve_price} for asset: {asset_name}")
        
        try:
            # Show processing message
            processing_msg = await message.answer("⏳ <b>Processing...</b>\nFetching asset data from pepe.wtf", 
                                                parse_mode="HTML")
            
            # Fetch asset data
            asset_data = await fetch_asset_data(asset_name)
            logging.info(f"Fetched asset data: {asset_data}")
            
            # Update processing message
            await processing_msg.edit_text("🎨 <b>Processing...</b>\nCreating stylized auction card", 
                                         parse_mode="HTML")
            
            # Create auction message
            auction_message = create_enhanced_auction_message(asset_data, reserve_price)
            logging.info("Auction message created successfully")
            
            # Try to download and send image
            image_url = asset_data.get('image_url', '')
            if image_url and 'placeholder' not in image_url.lower():
                try:
                    # Download image
                    image_data = await download_image(image_url)
                    
                    # Save temporarily
                    temp_image_path = f"temp_{message.from_user.id}_{asset_name}.jpg"
                    with open(temp_image_path, 'wb') as f:
                        f.write(image_data)
                    
                    # Send image with caption
                    await message.answer_photo(
                        FSInputFile(temp_image_path),
                        caption=auction_message,
                        parse_mode="HTML"
                    )
                    
                    # Clean up temp file
                    try:
                        os.remove(temp_image_path)
                    except:
                        pass
                        
                except Exception as img_error:
                    logging.warning(f"Could not send image: {img_error}")
                    # Send text-only message as fallback
                    await message.answer("🖼️ <b>Asset Image</b>\n"
                                        f"<a href='{image_url}'>View Image</a>\n\n"
                                        f"{auction_message}",
                                        parse_mode="HTML")
            else:
                # Send text-only message
                await message.answer(auction_message, parse_mode="HTML")
            
            # Clear user state
            await state.clear()
            
            # Delete processing message
            try:
                await processing_msg.delete()
            except:
                pass
                
        except Exception as e:
            logging.error(f"Error processing auction: {str(e)}")
            await message.answer(f"❌ <b>Error</b>\nCould not fetch asset data: {str(e)}\n\n"
                                f"Please make sure '{asset_name}' is a valid asset on pepe.wtf", 
                                parse_mode="HTML")
            await state.clear()
    
    # Add a default handler for unhandled messages
    @dp.message()
    async def echo_handler(message: Message) -> None:
        """Handler for unhandled messages"""
        logging.info(f"Unhandled message from user {message.from_user.id}: {message.text}")
        await message.answer("🤖 <b>I don't understand this command.</b>\n\n"
                            "Use /auction to create an auction card\n"
                            "Use /help for more information", 
                            parse_mode="HTML")

    logging.info("Starting bot polling...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())