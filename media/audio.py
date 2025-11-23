import os
import shutil
import random
from pathlib import Path
from typing import Optional
from config import MUSIC_DIR, OUTPUT_DIR, MAX_RETRIES
from config import DEFAULT_VOICE_VOLUME, DEFAULT_MUSIC_VOLUME, AUDIO_SAMPLE_RATE, AUDIO_CHANNELS, AUDIO_EXTENSIONS, FFMPEG_PATH
import subprocess
from utils.helpers import backoff_sleep

def create_tts(quote: str, author: str, out_path: str) -> bool:
    """Generates TTS audio from quote and author using edge-tts with optimized voice and speed."""
    import asyncio
    from edge_tts import Communicate
    
    text = f"....{quote}...... Please like and subscribe!"
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    async def text_to_speech():
        """Async function to generate TTS using edge-tts with best voice configuration."""
        tmp_path = out_path + ".tmp"
        try:
            # Use en-US-GuyNeural for deep, powerful male voice (most reliable)
            # rate="-30%" makes speech 30% slower for better clarity and impact
            communicate = Communicate(
                text=text,
                voice="en-US-GuyNeural",  # Deep, professional male voice
                rate="-10%"               # 30% slower for better clarity
            )
            await communicate.save(tmp_path)
            
            # Verify file was created before replacing
            if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 0:
                os.replace(tmp_path, out_path)
                print(f"[OK] Voice generated successfully (edge-tts): {os.path.basename(out_path)}")
                return True
            else:
                raise Exception("Generated file is empty or doesn't exist")
        except Exception as e:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except:
                    pass
            raise e
    
    for attempt in range(MAX_RETRIES):
        try:
            # Run async function in synchronous context
            asyncio.run(text_to_speech())
            return True
        except Exception as e:
            print(f"[WARNING] edge-tts failed (attempt {attempt+1}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES - 1:
                backoff_sleep(attempt)
    
    return False

def get_background_music(dest_path: str) -> Optional[str]:
    """Randomly selects and copies a music file from MUSIC_DIR to destination path."""
    if not MUSIC_DIR or not os.path.isdir(MUSIC_DIR):
        print("[WARNING] MUSIC_DIR not set or invalid. Proceeding without background music.")
        return None

    try:
        # Get all music files using pathlib
        music_files = []
        for ext in AUDIO_EXTENSIONS:
            music_files.extend(list(Path(MUSIC_DIR).glob(f"*{ext}")))
            music_files.extend(list(Path(MUSIC_DIR).glob(f"*{ext.upper()}")))
        
        if not music_files:
            print(f"[WARNING] No music files found in: {MUSIC_DIR}")
            return None

        # Pick a random music file
        selected_music = random.choice(music_files)
        
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        shutil.copy2(selected_music, dest_path)
        print(f"[MUSIC] Random music selected: {selected_music.name}")
        print(f"[MUSIC] Music copied to: {dest_path}")
        return dest_path
        
    except Exception as e:
        print(f"[ERROR] Failed to copy music: {e}")
        return None

# Utility function to validate audio file
def validate_audio_file(file_path: str) -> bool:
    """Validate that an audio file exists and has content."""
    return os.path.exists(file_path) and os.path.getsize(file_path) > 0

def cleanup_temp_files(directory: str, pattern: str = "*.tmp"):
    """Clean up temporary files in the given directory."""
    import glob
    for tmp_file in glob.glob(os.path.join(directory, pattern)):
        try:
            os.remove(tmp_file)
            print(f"[CLEANUP] Cleaned up: {tmp_file}")
        except Exception as e:
            print(f"[WARNING] Failed to clean up {tmp_file}: {e}")