import os

# =========================
# Output & Video Settings
# =========================
OUTPUT_DIR = "output"

MUSIC_DIR = "C:\n8n-shorts\motivational_video_generator\music"   # Folder containing your background tracks

MAX_RETRIES = 3


VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
WATERMARK_TEXT = "DigitalDuniyaByMaru"

# =========================
# API Keys (set via env or hardcoded)
# =========================
API_NINJAS_KEY = os.environ.get("API_NINJAS_KEY", "wKbRSqeA8jBtnOoPYMsDNg==kQaVdys4ahj5BK5g")
FAVQS_KEY = os.environ.get("FAVQS_KEY", "e72a65f4bf4b4d4a9927acea642ff549")
PEXELS_KEY = os.environ.get("PEXELS_KEY", "TqQ09x24HmyKdKWLSPBqEe4QYyOVcSxTSWJxHgxTuCu6hhGKaPZEAQhi")
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "53048266-e6c78d1af72d644af2df5823c")
OPENROUTER_KEY = os.environ.get("OPENROUTER_KEY", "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")

# =========================
# Paths
# =========================
DEFAULT_FFMPEG_PATH = r"C:\Users\marut\ffmpeg-8.0-essentials_build_gyan\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"
#MUSIC_FILE_PATH = r"C:/n8n-shorts/youtube_short_genrarator/music/mixkit-carry-on-1091.mp3"

# =========================
# Networking & Retry
# =========================
REQUEST_TIMEOUT = 12
MAX_RETRIES = 3
BACKOFF_FACTOR = 1.5

# =========================
# YouTube Upload
# =========================
USE_YOUTUBE_UPLOAD = True
YOUTUBE_OAUTH_CLIENT_SECRETS = r"C:/Users/marut/Downloads/client_secret_877334116839-lunldn5du5a5rs9g3299c8be6n9jhgjg.apps.googleusercontent.com.json"
YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
YOUTUBE_TOKEN_FILE = "youtube_token.json"

# =========================
# OpenRouter (SEO)
# =========================
OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

# =========================
# Fallback Quotes
# =========================
FALLBACK_QUOTES = [
    ("Believe in yourself and all that you are.", "Unknown"),
    ("Success is not for the lazy.", "Unknown"),
    ("Don't wait. The time will never be just right.", "Napoleon Hill"),
]
