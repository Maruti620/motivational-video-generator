import os
import time
import json
from quotes.quote_sources import get_quote   # now returns (quote, author, language)
from media.images import get_background_image, create_quote_image
from media.audio import create_tts, get_background_music
from media.video import mix_audio_and_make_video
from seo.metadata import generate_seo_meta
# from youtube.uploader import upload_to_youtube
from utils.helpers import safe_filename
from config import OUTPUT_DIR, USE_YOUTUBE_UPLOAD

# =========================================
# Process One Video
# =========================================
def process_single_video():
    # Step 1: Get quote, author, and language
    quote, author, language = get_quote()
    print(f"\n[TARGET] Quote: \"{quote}\" — {author} ({language})")

    # Step 2: Background image
    bg_path = os.path.join(OUTPUT_DIR, "bg.jpg")
    if not get_background_image(bg_path):
        raise RuntimeError("[ERROR] Background image failed")

    # Step 3: Quote image (multilingual)
    quote_img = os.path.join(OUTPUT_DIR, "quote.jpg")
    if not create_quote_image(bg_path, quote, author, language, quote_img):
        raise RuntimeError("[ERROR] Quote image failed")

    # Step 4: Voice (TTS)
    voice_path = os.path.join(OUTPUT_DIR, f"voice_{safe_filename(author)}.mp3")
    if not create_tts(quote, author, voice_path):
        raise RuntimeError("[ERROR] TTS failed")

    # Step 5: Background music
    music_path = os.path.join(OUTPUT_DIR, "music.mp3")
    music = get_background_music(music_path)

    # Step 6: Final video
    out_video = os.path.join(OUTPUT_DIR, f"motivational_{int(time.time())}.mp4")
    if not mix_audio_and_make_video(quote_img, voice_path, music, out_video):
        raise RuntimeError("[ERROR] Video creation failed")

    # Step 7: SEO metadata
    meta = generate_seo_meta(quote, author)
    with open(os.path.join(OUTPUT_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    # Step 8: Optional YouTube upload
    if USE_YOUTUBE_UPLOAD:
        upload_to_youtube(out_video, meta)

    print(f"[OK] Done: {out_video}\n")

# =========================================
# Countdown Function (with live display)
# =========================================
def countdown(seconds):
    for remaining in range(seconds, 0, -1):
        mins, secs = divmod(remaining, 60)
        time_display = f"{mins:02d}:{secs:02d}"
        print(f"\r⏳ Next video in {time_display} (mm:ss)", end="", flush=True)
        time.sleep(1)
    print("\r[RUN] Time’s up! Creating next video...           ")

# =========================================
# Main Loop — run every hour
# =========================================
def auto_loop():
    print("[EMOJI] Auto Video Creator Started (runs every 1 hour)\n")
    while True:
        try:
            process_single_video()
        except Exception as e:
            print(f"[WARNING] Error: {e}")
        print("[TIME] Waiting 1 hour before next run...\n")
        countdown(3600)  # 3600 seconds = 1 hour

if __name__ == "__main__":
    auto_loop()
