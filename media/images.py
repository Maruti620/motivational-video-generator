import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from config import PEXELS_KEY, PIXABAY_KEY, VIDEO_WIDTH, VIDEO_HEIGHT, WATERMARK_TEXT
from utils.helpers import safe_request_json, download_file, load_font

def get_background_image(dest_path: str) -> bool:
    """Downloads a motivational background image or creates a fallback."""
    if try_pexels(dest_path):
        return True
    if try_pixabay(dest_path):
        return True
    return create_fallback_image(dest_path)

def try_pexels(dest_path: str) -> bool:
    if not PEXELS_KEY:
        return False
    print("→ Searching Pexels for background image...")
    data = safe_request_json(
        "https://api.pexels.com/v1/search",
        headers={"Authorization": PEXELS_KEY},
        params={"query": "motivational nature landscape", "orientation": "portrait", "per_page": 15, "size": "large"},
    )
    if data and data.get("photos"):
        photo = random.choice(data["photos"])
        image_url = photo.get("src", {}).get("portrait") or photo.get("src", {}).get("original")
        if image_url and download_file(image_url, dest_path, min_bytes=8 * 1024):
            print("🖼️ Downloaded background from Pexels.")
            return True
    return False

def try_pixabay(dest_path: str) -> bool:
    if not PIXABAY_KEY:
        return False
    print("→ Searching Pixabay for background image...")
    data = safe_request_json(
        "https://pixabay.com/api/",
        params={"key": PIXABAY_KEY, "orientation": "vertical", "per_page": 20, "q": "nature+landscape+sky+motivation", "min_height": VIDEO_HEIGHT},
    )
    if data and data.get("hits"):
        hit = random.choice(data["hits"])
        image_url = hit.get("largeImageURL") or hit.get("webformatURL")
        if image_url and download_file(image_url, dest_path, min_bytes=8 * 1024):
            print("🖼️ Downloaded background from Pixabay.")
            return True
    return False

def create_fallback_image(dest_path: str) -> bool:
    print("ℹ️ Creating fallback background image.")
    try:
        img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), color=(24, 24, 28))
        draw = ImageDraw.Draw(img)
        font = load_font(48)
        text = "Motivational Short"
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(((VIDEO_WIDTH - tw) / 2, (VIDEO_HEIGHT - th) / 2 - 40), text, fill="white", font=font)
        img.save(dest_path, format="JPEG")
        print("🖼️ Fallback background created.")
        return True
    except Exception as e:
        print(f"❗ Failed to create fallback image: {e}")
        return False

def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> str:
    """Wraps text to fit within a given width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = cur + (" " if cur else "") + w
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines)

def create_quote_image(bg_path: str, quote: str, author: str, out_path: str) -> bool:
    """Creates an image with the quote and author overlaid."""
    try:
        img = Image.open(bg_path).convert("RGB").resize((VIDEO_WIDTH, VIDEO_HEIGHT))
        img = ImageEnhance.Brightness(img).enhance(0.7)
    except Exception as e:
        print(f"❗ Failed opening background image: {e}")
        return False

    draw = ImageDraw.Draw(img)
    font_main = load_font(64)
    font_author = load_font(36)
    font_wm = load_font(28)

    margin = 120
    max_w = VIDEO_WIDTH - margin * 2
    wrapped = wrap_text(quote, font_main, max_w, draw)
    lines = wrapped.split("\n")
    line_h = draw.textbbox((0, 0), "Ay", font=font_main)[3]
    total_h = line_h * len(lines)
    y_start = (VIDEO_HEIGHT - total_h) / 2 - 60

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font_main)
        x = (VIDEO_WIDTH - (bbox[2] - bbox[0])) / 2
        y = y_start + i * line_h
        draw.text((x + 2, y + 2), line, font=font_main, fill=(0, 0, 0))
        draw.text((x, y), line, font=font_main, fill=(255, 255, 255))

    author_text = f"- {author}"
    bbox_a = draw.textbbox((0, 0), author_text, font=font_author)
    ax = (VIDEO_WIDTH - (bbox_a[2] - bbox_a[0])) / 2
    ay = y_start + total_h + 20
    draw.text((ax + 1, ay + 1), author_text, font=font_author, fill=(0, 0, 0))
    draw.text((ax, ay), author_text, font=font_author, fill=(200, 200, 200))

    draw.text((50, VIDEO_HEIGHT - 80), WATERMARK_TEXT, font=font_wm, fill=(180, 180, 180))
    img.save(out_path, format="JPEG", quality=90)
    print("🖼️ Quote image created.")
    return True
