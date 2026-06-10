#!/usr/bin/env python3
"""
Animated GIF creator for bulk auction image carousels.
Creates horizontally scrolling animated GIFs from asset images.
"""

import asyncio
import aiohttp
from PIL import Image, ImageDraw, ImageFont
import io
import logging

logger = logging.getLogger(__name__)

class AnimatedGifCreator:
    def __init__(self, canvas_width=800, canvas_height=600, scroll_speed=15):
        """
        Initialize the animated GIF creator.
        
        Args:
            canvas_width: Width of the GIF canvas
            canvas_height: Height of the GIF canvas  
            scroll_speed: Number of pixels to scroll per frame
        """
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.scroll_speed = scroll_speed
        self.image_size = (250, 350)  # Even smaller for ultra-fast uploads
        self.padding = 10  # Minimal padding
        self.max_frames = 50  # Very small frame count for guaranteed upload success
        
    async def download_and_resize_image(self, url: str) -> Image.Image:
        """Download and resize an image from URL."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        image = Image.open(io.BytesIO(image_data))
                        
                        # Convert to RGB if necessary
                        if image.mode in ('RGBA', 'LA', 'P'):
                            background = Image.new('RGB', image.size, (255, 255, 255))
                            if image.mode == 'P':
                                image = image.convert('RGBA')
                            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                            image = background
                        
                        # Resize to standard size while maintaining aspect ratio
                        image.thumbnail(self.image_size, Image.Resampling.LANCZOS)
                        
                        # Create a portrait canvas and center the image
                        portrait_image = Image.new('RGB', self.image_size, (240, 240, 240))
                        x = (self.image_size[0] - image.width) // 2
                        y = (self.image_size[1] - image.height) // 2
                        portrait_image.paste(image, (x, y))
                        
                        return portrait_image
                    else:
                        logger.warning(f"Failed to download image from {url}: {response.status}")
                        return self._create_placeholder_image()
        except Exception as e:
            logger.error(f"Error downloading image from {url}: {e}")
            return self._create_placeholder_image()
    
    def _create_placeholder_image(self) -> Image.Image:
        """Create a placeholder image when download fails."""
        image = Image.new('RGB', self.image_size, (200, 200, 200))
        draw = ImageDraw.Draw(image)
        
        # Try to load a font, fall back to default if not available
        try:
            font = ImageFont.truetype("Arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        text = "Image\nNot Found"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (self.image_size[0] - text_width) // 2
        y = (self.image_size[1] - text_height) // 2
        
        draw.text((x, y), text, fill=(100, 100, 100), font=font, align='center')
        return image
    
    async def create_scrolling_gif(self, image_urls: list[str], output_path: str, duration_per_frame=100) -> str:
        """
        Create an animated GIF with horizontally scrolling images.
        
        Args:
            image_urls: List of image URLs to include in the carousel
            output_path: Path where to save the GIF
            duration_per_frame: Duration of each frame in milliseconds
            
        Returns:
            Path to the created GIF file
        """
        if not image_urls:
            logger.error("No image URLs provided")
            raise ValueError("No image URLs provided")
        
        logger.info(f"Creating animated GIF with {len(image_urls)} images")
        
        # Download and resize all images
        images = []
        for i, url in enumerate(image_urls):
            logger.info(f"Downloading image {i+1}/{len(image_urls)}: {url}")
            image = await self.download_and_resize_image(url)
            images.append(image)
        
        if not images:
            raise ValueError("No valid images could be downloaded")
        
        # Calculate total width needed for all images
        image_width = self.image_size[0] + self.padding
        total_content_width = len(images) * image_width
        
        # Create the scrolling animation frames
        frames = []
        
        # For seamless looping, we only need frames for one complete cycle
        # The cycle completes when we've scrolled exactly one full content width
        num_frames = min(total_content_width // self.scroll_speed, self.max_frames)
        
        logger.info(f"Creating {num_frames} animation frames for seamless loop")
        
        for frame_num in range(num_frames):
            # Create canvas for this frame
            canvas = Image.new('RGB', (self.canvas_width, self.canvas_height), (245, 245, 245))
            
            # Calculate current scroll offset (modulo for seamless looping)
            current_offset = (frame_num * self.scroll_speed) % total_content_width
            
            # Center the images vertically
            y = (self.canvas_height - self.image_size[1]) // 2
            
            # Draw each image at its current position
            for i, image in enumerate(images):
                # Calculate base x position for this image
                base_x = i * image_width
                
                # Calculate current x position with scroll offset
                x_pos = base_x - current_offset
                
                # For seamless looping, also draw the image at the "wrapped" position
                x_pos_wrapped = x_pos + total_content_width
                
                # Draw the image if it's visible on canvas (check both positions)
                for x in [x_pos, x_pos_wrapped]:
                    if x > -image_width and x < self.canvas_width:
                        canvas.paste(image, (int(x), y))
            
            frames.append(canvas)
        
        # Save as animated GIF with very aggressive optimization
        logger.info(f"Saving animated GIF to {output_path}")
        frames[0].save(
            output_path,
            save_all=True,
            append_images=frames[1:],
            duration=duration_per_frame,
            loop=0,  # Infinite loop
            optimize=True,
            quality=40,  # Ultra low quality for tiny file size
            method=6     # Use best compression method
        )
        
        logger.info(f"Animated GIF created successfully: {output_path}")
        return output_path

# Convenience function for easy usage
async def create_bulk_auction_gif(image_urls: list[str], output_path: str) -> str:
    """
    Create an animated GIF for bulk auction images.
    
    Args:
        image_urls: List of asset image URLs
        output_path: Where to save the GIF
        
    Returns:
        Path to the created GIF
    """
    creator = AnimatedGifCreator(
        canvas_width=500,  # Even smaller canvas
        canvas_height=400,  # Compact height
        scroll_speed=20  # Very fast scroll for minimal frames
    )
    
    return await creator.create_scrolling_gif(
        image_urls=image_urls,
        output_path=output_path,
        duration_per_frame=150  # Slower frames for tiny file
    )
