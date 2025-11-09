import os
import shutil
import random
from typing import Optional
from config import MUSIC_DIR, OUTPUT_DIR, MAX_RETRIES  # <-- replace MUSIC_FILE_PATH with MUSIC_DIR
from utils.helpers import backoff_sleep

def create_tts(quote: str, author: str, out_path: str) -> bool:
    """Generates TTS audio from quote and author using gTTS."""
    from gtts import gTTS  # import inside to avoid unnecessary loading

    text = f"{quote}. — by {author}."
    for attempt in range(MAX_RETRIES):
        try:
            tts = gTTS(text=text, lang="en")
            tmp = out_path + ".tmp"
            tts.save(tmp)
            os.replace(tmp, out_path)
            print("🎤 Voice generated (gTTS).")
            return True
        except Exception as e:
            print(f"⚠️ gTTS failed ({attempt+1}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES - 1:
                backoff_sleep(attempt)
    return False


def get_background_music(dest_path: str) -> Optional[str]:
    """Randomly selects and copies a music file from MUSIC_DIR to destination path."""
    if not MUSIC_DIR or not os.path.isdir(MUSIC_DIR):
        print("⚠️ MUSIC_DIR not set or invalid. Proceeding without background music.")
        return None

    # Get all music files (e.g., mp3, wav)
    music_files = [f for f in os.listdir(MUSIC_DIR)
                   if f.lower().endswith(('.mp3', '.wav', '.m4a'))]

    if not music_files:
        print(f"⚠️ No music files found in: {MUSIC_DIR}")
        return None

    # Pick a random music file
    selected_music = random.choice(music_files)
    src_path = os.path.join(MUSIC_DIR, selected_music)

    try:
        shutil.copy2(src_path, dest_path)
        print(f"🎵 Random music selected: {selected_music}")
        print(f"🎵 Music copied to: {dest_path}")
        return dest_path
    except Exception as e:
        print(f"❗ Failed to copy music: {e}")
        return None
