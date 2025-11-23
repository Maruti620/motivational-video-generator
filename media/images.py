import os
import random
import requests
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from typing import Tuple, Optional, Dict
from pathlib import Path
from config import PEXELS_KEY, PIXABAY_KEY, VIDEO_WIDTH, VIDEO_HEIGHT, WATERMARK_TEXT, OUTPUT_DIR
from config import FONT_PATHS, FONT_SIZES, BACKGROUND_BRIGHTNESS, BACKGROUND_CONTRAST, IMAGE_QUALITY
from utils.helpers import safe_request_json, download_file, load_font

class ImageGenerator:
    def __init__(self):
        self.search_terms = [
            "motivational landscape", "inspirational nature", "serene mountains",
            "calm ocean", "beautiful sunset", "starry night", "forest path",
            "morning sunrise", "peaceful lake", "mountain peak"
        ]

    def get_background_image(self, dest_path: str) -> bool:
        """Downloads a motivational background image or creates a fallback."""
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        # Try multiple sources with weighted randomness
        sources = [
            (self.try_pexels, 4),      # Highest priority
            (self.try_pixabay, 3),     # Medium priority  
            (self.create_fallback_image, 1)  # Last resort
        ]
        
        # Shuffle sources but respect weights
        for source_func, weight in sorted(sources, key=lambda x: random.random() * x[1], reverse=True):
            if source_func(dest_path):
                return True
        
        return False

    def try_pexels(self, dest_path: str) -> bool:
        """Try to download image from Pexels."""
        if not PEXELS_KEY:
            print("[SKIP] Pexels API key not configured")
            return False
        
        # Check if key looks valid (should be at least 40 chars for v1 API)
        if len(PEXELS_KEY) < 40:
            print("[ERROR] Pexels API key appears invalid (too short)")
            print("        Get a valid key from: https://www.pexels.com/api/new/")
            return False
            
        print("[SEARCH] Searching Pexels for background image...")
        
        for term in random.sample(self.search_terms, min(3, len(self.search_terms))):
            try:
                response = requests.get(
                    "https://api.pexels.com/v1/search",
                    headers={"Authorization": PEXELS_KEY},
                    params={
                        "query": term, 
                        "orientation": "portrait", 
                        "per_page": 20, 
                        "size": "large"
                    },
                    timeout=10
                )
                
                if response.status_code == 401:
                    print(f"[ERROR] Pexels API Authentication Failed (401)")
                    print(f"        Your API key may be invalid or expired")
                    print(f"        Get a new key from: https://www.pexels.com/api/new/")
                    return False
                elif response.status_code == 429:
                    print(f"[WARN] Pexels rate limit exceeded - switching to Pixabay")
                    return False
                elif response.status_code != 200:
                    print(f"[WARN] Pexels API error {response.status_code} for term '{term}'")
                    continue
                
                data = response.json()
                
                if data and data.get("photos"):
                    # Prefer higher quality images
                    valid_photos = [
                        p for p in data["photos"] 
                        if p.get("width", 0) >= VIDEO_WIDTH and p.get("height", 0) >= VIDEO_HEIGHT
                    ]
                    
                    if not valid_photos:
                        valid_photos = data["photos"]  # Fall back to all photos
                        
                    photo = random.choice(valid_photos)
                    image_url = (photo.get("src", {}).get("portrait") or 
                                photo.get("src", {}).get("large") or 
                                photo.get("src", {}).get("original"))
                    
                    if image_url and download_file(image_url, dest_path, min_bytes=50 * 1024):
                        print(f"[OK] Downloaded Pexels image: {term}")
                        return True
                        
            except requests.exceptions.Timeout:
                print(f"[WARN] Pexels request timeout for term '{term}'")
                continue
            except Exception as e:
                print(f"[WARN] Pexels error: {str(e)}")
                continue
                    
        return False

    def try_pixabay(self, dest_path: str) -> bool:
        """Try to download image from Pixabay."""
        if not PIXABAY_KEY:
            print("[SKIP] Pixabay API key not configured")
            return False
        
        if len(PIXABAY_KEY) < 30:
            print("[ERROR] Pixabay API key appears invalid (too short)")
            print("        Get a valid key from: https://pixabay.com/api/")
            return False
            
        print("[SEARCH] Searching Pixabay for background image...")
        
        try:
            response = requests.get(
                "https://pixabay.com/api/",
                params={
                    "key": PIXABAY_KEY, 
                    "orientation": "vertical", 
                    "per_page": 30, 
                    "q": "nature landscape motivational inspirational beautiful scenery",
                    "min_width": VIDEO_WIDTH,
                    "min_height": VIDEO_HEIGHT,
                    "editors_choice": "true"  # Higher quality images
                },
                timeout=10
            )
            
            if response.status_code == 400:
                print(f"[ERROR] Pixabay API Invalid Request (400)")
                print(f"        Your API key may be invalid")
                print(f"        Get a new key from: https://pixabay.com/api/")
                return False
            elif response.status_code == 401:
                print(f"[ERROR] Pixabay API Authentication Failed (401)")
                return False
            elif response.status_code != 200:
                print(f"[WARN] Pixabay API error {response.status_code}")
                return False
            
            data = response.json()
            
            if data and data.get("hits"):
                # Filter by minimum size and prefer higher resolution
                valid_hits = [
                hit for hit in data["hits"]
                if hit.get("imageWidth", 0) >= VIDEO_WIDTH and hit.get("imageHeight", 0) >= VIDEO_HEIGHT
            ]
            
            if not valid_hits:
                valid_hits = data["hits"]  # Fall back to all hits
                
            hit = random.choice(valid_hits)
            image_url = hit.get("largeImageURL") or hit.get("webformatURL")
            
            if image_url and download_file(image_url, dest_path, min_bytes=50 * 1024):
                print("[OK] Downloaded Pixabay image")
                return True
                
        except requests.exceptions.Timeout:
            print("[WARN] Pixabay request timeout")
        except Exception as e:
            print(f"[WARN] Pixabay error: {str(e)}")
                
        return False

    def create_fallback_image(self, dest_path: str) -> bool:
        """Create a gradient fallback background."""
        print("[CREATE] Creating fallback background image...")
        
        try:
            # Create a gradient background
            img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT))
            draw = ImageDraw.Draw(img)
            
            # Simple gradient from dark to lighter
            for y in range(VIDEO_HEIGHT):
                ratio = y / VIDEO_HEIGHT
                r = int(20 + 30 * ratio)
                g = int(25 + 40 * ratio)
                b = int(30 + 35 * ratio)
                draw.line([(0, y), (VIDEO_WIDTH, y)], fill=(r, g, b))
            
            # Add some subtle noise/texture
            img = self.add_texture(img)
            
            # Add motivational text
            draw = ImageDraw.Draw(img)
            try:
                font = load_font(48)
                text = "Daily Motivation"
                bbox = draw.textbbox((0, 0), text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                x = (VIDEO_WIDTH - tw) / 2
                y = (VIDEO_HEIGHT - th) / 2 - 40
                
                # Text shadow
                draw.text((x + 3, y + 3), text, fill=(0, 0, 0, 128), font=font)
                # Main text
                draw.text((x, y), text, fill="green", font=font)
            except Exception as font_error:
                print(f"[WARNING] Could not load font for fallback: {font_error}")
            
            img.save(dest_path, format="JPEG", quality=95)
            print("[OK] Fallback background created")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to create fallback image: {e}")
            return False

    def add_texture(self, img: Image.Image) -> Image.Image:
        """Add subtle texture to image."""
        try:
            # Create a noise overlay
            noise = Image.new("L", img.size, 0)
            pixels = []
            for _ in range(img.size[0] * img.size[1]):
                pixels.append(random.randint(0, 20))  # Very subtle noise
            noise.putdata(pixels)
            
            # Blend with original image
            result = Image.blend(img.convert("RGBA"), 
                               Image.merge("RGBA", (noise, noise, noise, noise)), 
                               0.03)
            return result.convert("RGB")
        except:
            return img  # Return original if texture fails

    def wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> str:
        """Wrap text to fit within maximum width."""
        words = text.split()
        if not words:
            return ""
        
        lines = []
        current_line = words[0]
        
        for word in words[1:]:
            test_line = current_line + " " + word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            text_width = bbox[2] - bbox[0]
            
            if text_width <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        
        lines.append(current_line)
        return "\n".join(lines)

    def calculate_text_dimensions(self, text: str, font: ImageFont.FreeTypeFont, draw: ImageDraw.ImageDraw) -> Tuple[int, int]:
        """Calculate width and height of text."""
        if not text:
            return 0, 0
            
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]

    def create_quote_image(self, bg_path: str, quote: str, author: str, language: str, output_path: str) -> bool:
        """Create quote image with proper text overlay."""
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Load and prepare background
            if not os.path.exists(bg_path):
                print(f"[ERROR] Background image not found: {bg_path}")
                return False
                
            with Image.open(bg_path) as bg_img:
                img = bg_img.convert("RGB").resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.Resampling.LANCZOS)
            
            # Enhance background for better text readability
            img = ImageEnhance.Brightness(img).enhance(BACKGROUND_BRIGHTNESS)
            img = ImageEnhance.Contrast(img).enhance(BACKGROUND_CONTRAST)
            
            draw = ImageDraw.Draw(img)
            
            # Load fonts with fallbacks
            font_main, font_author, font_wm = self.load_fonts(language)
            if not all([font_main, font_author, font_wm]):
                return False

            # Calculate text layout with better spacing
            margin = 80
            max_text_width = VIDEO_WIDTH - margin * 2
            
            # Wrap and render quote text - improved positioning
            wrapped_quote = self.wrap_text(quote, font_main, max_text_width, draw)
            if not self.render_text_with_shadow(draw, wrapped_quote, font_main, VIDEO_WIDTH, VIDEO_HEIGHT - 200):
                return False

            # Render author text - more separation from quote
            author_text = f"- {author}"
            if not self.render_author_text(draw, author_text, font_author, VIDEO_WIDTH, VIDEO_HEIGHT - 140):
                return False

            # Add watermark
            draw.text((50, VIDEO_HEIGHT - 80), WATERMARK_TEXT, font=font_wm, fill=(180, 180, 180, 200))

            # Save final image
            img.save(output_path, format="JPEG", quality=IMAGE_QUALITY, optimize=True)
            print(f"[OK] Quote image created in {language}: {os.path.basename(output_path)}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to create quote image: {e}")
            return False

    def load_fonts(self, language: str) -> Tuple[Optional[ImageFont.FreeTypeFont], ...]:
        """Load appropriate fonts for the given language."""
        try:
            font_path = FONT_PATHS.get(language, FONT_PATHS["english"])
            
            if not os.path.exists(font_path):
                print(f"[WARNING] Font not found: {font_path}, using fallback")
                # Try to find any available font
                for path in FONT_PATHS.values():
                    if os.path.exists(path):
                        font_path = path
                        break
                else:
                    raise FileNotFoundError("No fonts available")
            
            font_main = ImageFont.truetype(font_path, FONT_SIZES["quote"])
            font_author = ImageFont.truetype(font_path, FONT_SIZES["author"])
            font_wm = load_font(FONT_SIZES["watermark"])
            
            return font_main, font_author, font_wm
            
        except Exception as e:
            print(f"[ERROR] Failed to load fonts: {e}")
            return None, None, None

    def render_text_with_shadow(self, draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont, 
                              canvas_width: int, canvas_height: int) -> bool:
        """Render text with shadow effect and improved spacing."""
        try:
            lines = text.split("\n")
            line_height = self.calculate_text_dimensions("A", font, draw)[1]
            # Increase line spacing for better readability
            line_spacing = int(line_height * 1.4)  # 40% extra spacing between lines
            total_height = line_spacing * len(lines)
            
            y_start = (canvas_height - total_height) / 2 - 40
            
            for i, line in enumerate(lines):
                line_width, _ = self.calculate_text_dimensions(line, font, draw)
                
                x = (canvas_width - line_width) / 2  # Center align
                y = y_start + i * line_spacing
                
                # Shadow
                draw.text((x + 2, y + 2), line, font=font, fill=(0, 0, 0, 160))
                # Main text
                draw.text((x, y), line, font=font, fill=(255, 255, 255))
                
            return True
        except Exception as e:
            print(f"[ERROR] Failed to render text: {e}")
            return False

    def render_author_text(self, draw: ImageDraw.Draw, author_text: str, font: ImageFont.FreeTypeFont, 
                         canvas_width: int, base_y: int) -> bool:
        """Render author text."""
        try:
            author_width, author_height = self.calculate_text_dimensions(author_text, font, draw)
            author_x = (canvas_width - author_width) / 2
            author_y = base_y
            
            # Shadow
            draw.text((author_x + 1, author_y + 1), author_text, font=font, fill=(0, 0, 0, 160))
            # Main text
            draw.text((author_x, author_y), author_text, font=font, fill=(200, 200, 200))
            
            return True
        except Exception as e:
            print(f"[ERROR] Failed to render author text: {e}")
            return False

# Global image generator instance
_image_generator = ImageGenerator()

# Legacy functions for backward compatibility
def get_background_image(dest_path: str) -> bool:
    return _image_generator.get_background_image(dest_path)

def create_quote_image(bg_path: str, quote: str, author: str, language: str, output_path: str) -> bool:
    return _image_generator.create_quote_image(bg_path, quote, author, language, output_path)

def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> str:
    return _image_generator.wrap_text(text, font, max_width, draw)

# Utility function to validate image
def validate_image(file_path: str, min_width: int = 400, min_height: int = 600) -> bool:
    """Validate image meets minimum requirements."""
    try:
        with Image.open(file_path) as img:
            return img.width >= min_width and img.height >= min_height
    except:
        return False