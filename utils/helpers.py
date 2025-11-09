import os
import time
import shutil
import requests
from typing import Optional
from requests.exceptions import RequestException
from PIL import ImageFont
from config import DEFAULT_FFMPEG_PATH, MAX_RETRIES, REQUEST_TIMEOUT, BACKOFF_FACTOR

def backoff_sleep(attempt: int):
    """Exponential backoff sleep for retries."""
    delay = (BACKOFF_FACTOR ** attempt) * 0.5
    time.sleep(delay)

def safe_request_json(url: str, headers: dict = None, params: dict = None) -> Optional[dict]:
    """Performs a GET request with retries and returns JSON."""
    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except RequestException as e:
            print(f"⚠️ Request failed ({attempt+1}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES - 1:
                backoff_sleep(attempt)
    return None

def download_file(url: str, dest_path: str, min_bytes: int = 1024) -> bool:
    """Downloads a file with retry logic and minimum size check."""
    tmp = dest_path + ".tmp"
    for attempt in range(MAX_RETRIES):
        try:
            with requests.get(url, stream=True, timeout=REQUEST_TIMEOUT) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
            if os.path.getsize(tmp) < min_bytes:
                print(f"⚠️ File too small ({os.path.getsize(tmp)} bytes). Attempt {attempt+1}")
                os.remove(tmp)
                if attempt < MAX_RETRIES - 1:
                    backoff_sleep(attempt)
                continue
            os.replace(tmp, dest_path)
            return True
        except RequestException as e:
            print(f"⚠️ Download error ({attempt+1}/{MAX_RETRIES}): {e}")
            if os.path.exists(tmp):
                os.remove(tmp)
            if attempt < MAX_RETRIES - 1:
                backoff_sleep(attempt)
    return False

def find_ffmpeg() -> Optional[str]:
    """Returns path to ffmpeg binary, either from config or system PATH."""
    if DEFAULT_FFMPEG_PATH and os.path.isfile(DEFAULT_FFMPEG_PATH):
        return DEFAULT_FFMPEG_PATH
    return shutil.which("ffmpeg")

def safe_filename(text: str) -> str:
    """Sanitizes text for use as a filename."""
    out = "".join(c for c in text if c.isalnum() or c in ("-", "_", " ")).rstrip()
    out = out.replace(" ", "_")
    return out or "voice"

def load_font(size: int) -> ImageFont.FreeTypeFont:
    """Loads a system font or falls back to default."""
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\verdana.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()
