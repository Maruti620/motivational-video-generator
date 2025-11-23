import os
from pathlib import Path
from typing import List, Tuple

# =========================
# Project Structure
# =========================
PROJECT_ROOT = Path(__file__).parent
OUTPUT_DIR = PROJECT_ROOT / "output"
LOG_DIR = PROJECT_ROOT / "logs"
TEMP_DIR = PROJECT_ROOT / "temp"

# =========================
# Video Generation Settings
# =========================
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 60
VIDEO_BITRATE = "2500k"
AUDIO_BITRATE = "192k"
WATERMARK_TEXT = "DigitalDuniyaByMaru"

# Video duration limits (seconds)
MIN_VIDEO_DURATION = 30
MAX_VIDEO_DURATION = 160

# =========================
# Audio Settings
# =========================
MUSIC_DIR = PROJECT_ROOT / "music"  # Folder containing background tracks
DEFAULT_MUSIC_VOLUME = 0.35
DEFAULT_VOICE_VOLUME = 1.0
AUDIO_SAMPLE_RATE = 48000
AUDIO_CHANNELS = 2

# Supported audio formats
AUDIO_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.aac', '.ogg'}

# =========================
# Image Settings
# =========================
IMAGE_QUALITY = 99
BACKGROUND_BRIGHTNESS = 0.8
BACKGROUND_CONTRAST = 0.9

# Font settings
FONT_PATHS = {
    "english": PROJECT_ROOT / "fonts" / "Poppins" / "Poppins-Regular.ttf",
    "hindi": PROJECT_ROOT / "fonts" / "Anek_Kannada" / "AnekKannada-VariableFont_wdth,wght.ttf",
    "kannada": PROJECT_ROOT / "fonts" / "Noto_Sans" / "NotoSans-Italic-VariableFont_wdth,wght.ttf"
}

FONT_SIZES = {
    "quote": 42,
    "author": 20,
    "watermark": 15
}

# =========================
# API Keys (Priority: Environment Variables > Hardcoded)
# =========================
API_NINJAS_KEY = os.environ.get("API_NINJAS_KEY", "wKbRSqeA8jBtnOoPYMsDNg==kQaVdys4ahj5BK5g")
FAVQS_KEY = os.environ.get("FAVQS_KEY", "e72a65f4bf4b4d4a9927acea642ff549")  
PEXELS_KEY = os.environ.get("PEXELS_KEY", "TqQ09x24HmyKdKWLSPBqEe4QyOVcSxTSWJxHgxTuCu6hhGKaPZEAQhi")
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "53048266-e6c78d1af72d644af2df5823c")
OPENROUTER_KEY = os.environ.get("OPENROUTER_KEY", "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")

# =========================
# File Paths
# =========================
# FFmpeg configuration
DEFAULT_FFMPEG_PATH = os.environ.get("FFMPEG_PATH", 
    r"C:\Users\marut\ffmpeg-8.0-essentials_build_gyan\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe")

# Backwards-compatible alias expected by some modules
FFMPEG_PATH = DEFAULT_FFMPEG_PATH

# YouTube OAuth
YOUTUBE_OAUTH_CLIENT_SECRETS = os.environ.get("YOUTUBE_OAUTH_SECRETS", 
    r"C:/Users/marut/Downloads/client_secret_877334116839-lunldn5du5a5rs9g3299c8be6n9jhgjg.apps.googleusercontent.com.json")
YOUTUBE_TOKEN_FILE = PROJECT_ROOT / "youtube_token.json"

# =========================
# Networking & Retry Settings
# =========================
REQUEST_TIMEOUT = 12
MAX_RETRIES = 5
BACKOFF_FACTOR = 1.5
DOWNLOAD_CHUNK_SIZE = 8192
MAX_DOWNLOAD_SIZE = 50 * 1024 * 1024  # 50MB

# User agent for requests
USER_AGENT = "MotivationalVideoGenerator/1.0"

# =========================
# YouTube Upload Settings
# =========================
USE_YOUTUBE_UPLOAD = True
YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
YOUTUBE_CATEGORY_ID = "22"  # People & Blogs
YOUTUBE_PRIVACY_STATUS = "public"  # Options: "public", "private", "unlisted"
YOUTUBE_UPLOAD_RETRIES = 3

# =========================
# AI & SEO Settings
# =========================
OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODELS = [
    "huggingfaceh4/zephyr-7b-beta:free",
    "mistralai/mistral-7b-instruct:free",
    "gryphe/mythomax-l2-13b:free",
    "openchat/openchat-7b:free",
]

# If you have a local CLI LLM (ollama/localai/gpt4all) you can set
# the command to run via env var LOCAL_AI_CMD. The prompt will be
# piped to stdin and stdout is expected to contain the model response.
# Example (ollama): "ollama run --model llama2 --no-stream"
LOCAL_AI_CMD = os.environ.get("LOCAL_AI_CMD", "")
LOCAL_AI_TIMEOUT = int(os.environ.get("LOCAL_AI_TIMEOUT", "30"))

# SEO settings
MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 5000
MAX_TAGS_COUNT = 25

# =========================
# Content Settings
# =========================
# Fallback quotes for when APIs fail
FALLBACK_QUOTES: List[Tuple[str, str]] = [
    ("Believe in yourself and all that you are.", "Unknown"),
    ("Success is not for the lazy.", "Unknown"),
    ("Don't wait. The time will never be just right.", "Napoleon Hill"),
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("It does not matter how slowly you go as long as you do not stop.", "Confucius"),
]

# Quote categories for filtering
QUOTE_CATEGORIES = [
    "inspirational",
    "motivational", 
    "success",
    "life",
    "wisdom",
    "work",
    "perseverance",
    "dreams"
]

# Default song suggestions for SEO
DEFAULT_SONG_SUGGESTIONS = [
    "Epic Inspirational Piano - AudioJungle",
    "Motivational Uplifting Background - PremiumBeat",
    "Inspiring Cinematic Orchestral - Motion Array",
    "Positive Energy EDM - Storyblocks",
]

# =========================
# Language Settings
# =========================
SUPPORTED_LANGUAGES = ["english", "hindi", "kannada"]
DEFAULT_LANGUAGE = "hindi"

# Language-specific settings
LANGUAGE_CONFIG = {
    "english": {
        "hashtags": ["#motivation", "#inspiration", "#success", "#mindset"],
        "greeting": "Daily Motivation"
    },
    "hindi": {
        "hashtags": ["#प्रेरणा", "#मोटिवेशन", "#सफलता", "#जीवन"],
        "greeting": "दैनिक प्रेरणा"
    },
    "kannada": {
        "hashtags": ["#ಪ್ರೇರಣೆ", "#ಮೋಟಿವೇಶನ್", "#ಯಶಸ್ಸು", "#ಜೀವನ"],
        "greeting": "ದೈನಂದಿನ ಪ್ರೇರಣೆ"
    }
}

# =========================
# Validation Settings
# =========================
MIN_QUOTE_LENGTH = 10
MAX_QUOTE_LENGTH = 500
MIN_AUTHOR_LENGTH = 1
MAX_AUTHOR_LENGTH = 100

MIN_IMAGE_WIDTH = 400
MIN_IMAGE_HEIGHT = 600

MAX_FILENAME_LENGTH = 255

# =========================
# Performance & Cleanup
# =========================
ENABLE_CLEANUP = True
CLEANUP_MAX_AGE_HOURS = 24  # Clean files older than 24 hours
MAX_CONCURRENT_DOWNLOADS = 5

# =========================
# Debug & Logging
# =========================
DEBUG_MODE = os.environ.get("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
SAVE_TEMP_FILES = DEBUG_MODE  # Save temporary files only in debug mode

# =========================
# Configuration Validation
# =========================
def validate_config():
    """Validate critical configuration settings."""
    errors = []
    
    # Check required directories
    required_dirs = [OUTPUT_DIR, LOG_DIR, TEMP_DIR]
    for directory in required_dirs:
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            errors.append(f"Failed to create directory {directory}: {e}")
    
    # Check API keys
    if not API_NINJAS_KEY or API_NINJAS_KEY == "wKbRSqeA8jBtnOoPYMsDNg==kQaVdys4ahj5BK5g":
        errors.append("API_NINJAS_KEY is not set or is using placeholder value")
    
    if not FAVQS_KEY or FAVQS_KEY == "e72a65f4bf4b4d4a9927acea642ff549":
        errors.append("FAVQS_KEY is not set or is using placeholder value")
    
    # Check critical paths
    if USE_YOUTUBE_UPLOAD and not os.path.exists(YOUTUBE_OAUTH_CLIENT_SECRETS):
        errors.append(f"YouTube OAuth secrets file not found: {YOUTUBE_OAUTH_CLIENT_SECRETS}")
    
    if not os.path.exists(FFMPEG_PATH):
        errors.append(f"FFmpeg not found at: {FFMPEG_PATH}")
    
    # Check music directory
    if MUSIC_DIR and not os.path.exists(MUSIC_DIR):
        print(f"[WARNING] Music directory not found: {MUSIC_DIR}. Background music will be disabled.")
    
    if errors:
        print("[ERROR] Configuration errors found:")
        for error in errors:
            print(f"   - {error}")
        return False
    
    print("[OK] Configuration validated successfully")
    return True

# =========================
# Runtime Initialization
# =========================
# Create necessary directories on import
for directory in [OUTPUT_DIR, LOG_DIR, TEMP_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Validate configuration when module is imported
if __name__ != "__main__":
    validate_config()

# =========================
# Test Function
# =========================
if __name__ == "__main__":
    print("[CONFIG] Testing configuration...")
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Output Directory: {OUTPUT_DIR}")
    print(f"Video Dimensions: {VIDEO_WIDTH}x{VIDEO_HEIGHT}")
    print(f"API Keys Present: {bool(API_NINJAS_KEY and FAVQS_KEY)}")
    
    if validate_config():
        print("[OK] All configuration checks passed!")
    else:
        print("[ERROR] Configuration validation failed!")