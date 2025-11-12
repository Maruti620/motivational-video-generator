import os
import time
import shutil
import requests
import platform
import string
import re
from typing import Optional, Dict, Any, List
from pathlib import Path
from requests.exceptions import RequestException, Timeout, ConnectionError
from PIL import ImageFont, Image
from config import (
    DEFAULT_FFMPEG_PATH, MAX_RETRIES, REQUEST_TIMEOUT, BACKOFF_FACTOR,
    USER_AGENT, DOWNLOAD_CHUNK_SIZE, MAX_FILENAME_LENGTH
)

class RequestManager:
    """Manager for handling HTTP requests with retries and error handling."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': USER_AGENT or 'MotivationalVideoGenerator/1.0'
        })

    def safe_request_json(
        self, 
        url: str, 
        headers: Dict[str, str] = None, 
        params: Dict[str, Any] = None,
        method: str = 'GET',
        data: Dict[str, Any] = None
    ) -> Optional[Dict[str, Any]]:
        """Performs HTTP request with retries and returns JSON."""
        full_headers = {**self.session.headers, **(headers or {})}
        
        for attempt in range(MAX_RETRIES):
            try:
                if method.upper() == 'POST':
                    response = self.session.post(
                        url, 
                        headers=full_headers, 
                        params=params, 
                        json=data,
                        timeout=REQUEST_TIMEOUT
                    )
                else:
                    response = self.session.get(
                        url, 
                        headers=full_headers, 
                        params=params,
                        timeout=REQUEST_TIMEOUT
                    )
                
                response.raise_for_status()
                
                # Validate JSON response
                try:
                    return response.json()
                except ValueError as e:
                    print(f"[WARNING] Invalid JSON response: {e}")
                    return None
                    
            except Timeout:
                print(f"[TIMEOUT] Request timeout ({attempt+1}/{MAX_RETRIES}): {url}")
            except ConnectionError:
                print(f"[CONNECTION] Connection error ({attempt+1}/{MAX_RETRIES}): {url}")
            except RequestException as e:
                print(f"[WARNING] Request failed ({attempt+1}/{MAX_RETRIES}): {e}")
            
            if attempt < MAX_RETRIES - 1:
                backoff_sleep(attempt)
        
        return None

    def download_file(
        self, 
        url: str, 
        dest_path: str, 
        min_bytes: int = 1024,
        max_bytes: int = 50 * 1024 * 1024  # 50MB limit
    ) -> bool:
        """Downloads a file with retry logic, size validation, and progress tracking."""
        tmp_path = dest_path + ".tmp"
        
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        for attempt in range(MAX_RETRIES):
            try:
                print(f"[DOWNLOAD] Downloading: {os.path.basename(dest_path)} (attempt {attempt+1})")
                
                with self.session.get(
                    url, 
                    stream=True, 
                    timeout=REQUEST_TIMEOUT
                ) as response:
                    response.raise_for_status()
                    
                    # Check content length if available
                    content_length = response.headers.get('Content-Length')
                    if content_length:
                        file_size = int(content_length)
                        if file_size > max_bytes:
                            print(f"[ERROR] File too large: {file_size} bytes")
                            return False
                        if file_size < min_bytes:
                            print(f"[ERROR] File too small: {file_size} bytes")
                            return False
                    
                    # Download with progress
                    downloaded = 0
                    with open(tmp_path, 'wb') as file:
                        for chunk in response.iter_content(chunk_size=DOWNLOAD_CHUNK_SIZE):
                            if chunk:
                                file.write(chunk)
                                downloaded += len(chunk)
                                
                                # Check if we're exceeding max size during download
                                if downloaded > max_bytes:
                                    print(f"[ERROR] Download exceeded size limit")
                                    file.close()
                                    os.remove(tmp_path)
                                    return False
                    
                # Verify final file size
                if downloaded < min_bytes:
                    print(f"[ERROR] Downloaded file too small: {downloaded} bytes")
                    os.remove(tmp_path)
                    if attempt < MAX_RETRIES - 1:
                        backoff_sleep(attempt)
                    continue
                
                # Verify file integrity (basic check)
                if not self._verify_file_integrity(tmp_path):
                    print(f"[ERROR] File integrity check failed")
                    os.remove(tmp_path)
                    if attempt < MAX_RETRIES - 1:
                        backoff_sleep(attempt)
                    continue
                
                # Move temporary file to final destination
                os.replace(tmp_path, dest_path)
                print(f"[OK] Download completed: {os.path.basename(dest_path)} ({downloaded} bytes)")
                return True
                
            except Exception as e:
                print(f"[WARNING] Download error ({attempt+1}/{MAX_RETRIES}): {e}")
                
                # Clean up temporary file
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                    
                if attempt < MAX_RETRIES - 1:
                    backoff_sleep(attempt)
        
        return False

    def _verify_file_integrity(self, file_path: str) -> bool:
        """Basic file integrity check."""
        try:
            # Check if file exists and has content
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                return False
            
            # For images, try to open with PIL
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                try:
                    with Image.open(file_path) as img:
                        img.verify()  # Verify file integrity
                    return True
                except Exception:
                    return False
            
            # For audio files, basic header check
            if file_path.lower().endswith(('.mp3', '.wav', '.m4a')):
                # Simple check: file should start with appropriate headers
                with open(file_path, 'rb') as f:
                    header = f.read(12)
                    return len(header) >= 12  # Basic check
                    
            return True  # For other file types, assume valid
            
        except Exception:
            return False

# Global request manager instance
_request_manager = RequestManager()

def backoff_sleep(attempt: int, base_delay: float = 0.5):
    """Exponential backoff sleep for retries with jitter."""
    delay = (BACKOFF_FACTOR ** attempt) * base_delay
    # Add jitter to avoid thundering herd problem
    jitter = delay * 0.1 * (0.5 - (time.time() % 1))
    time.sleep(delay + jitter)

def safe_request_json(
    url: str, 
    headers: Dict[str, str] = None, 
    params: Dict[str, Any] = None
) -> Optional[Dict[str, Any]]:
    """Convenience function for safe JSON requests."""
    return _request_manager.safe_request_json(url, headers, params)

def download_file(
    url: str, 
    dest_path: str, 
    min_bytes: int = 1024
) -> bool:
    """Convenience function for file downloads."""
    return _request_manager.download_file(url, dest_path, min_bytes)

def find_ffmpeg() -> Optional[str]:
    """Returns path to ffmpeg binary, checking multiple locations."""
    # Check configured path first
    if DEFAULT_FFMPEG_PATH and os.path.isfile(DEFAULT_FFMPEG_PATH):
        return DEFAULT_FFMPEG_PATH
    
    # Check common installation locations
    common_paths = []
    
    if platform.system() == "Windows":
        common_paths.extend([
            r"C:\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
            r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
        ])
    elif platform.system() == "Darwin":  # macOS
        common_paths.extend([
            "/usr/local/bin/ffmpeg",
            "/opt/homebrew/bin/ffmpeg",
            "/usr/bin/ffmpeg",
        ])
    else:  # Linux and other Unix-like
        common_paths.extend([
            "/usr/local/bin/ffmpeg",
            "/usr/bin/ffmpeg",
            "/bin/ffmpeg",
            "/snap/bin/ffmpeg",
        ])
    
    # Check common paths
    for path in common_paths:
        if os.path.isfile(path):
            return path
    
    # Check system PATH
    return shutil.which("ffmpeg")

def safe_filename(text: str, max_length: int = MAX_FILENAME_LENGTH) -> str:
    """Sanitizes text for use as a filename across platforms."""
    if not text:
        return "unnamed"
    
    # Replace problematic characters
    valid_chars = "-_.() %s%s" % (string.ascii_letters, string.digits)
    filename = ''.join(c for c in text if c in valid_chars)
    
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    
    # Remove multiple underscores
    filename = re.sub(r'_+', '_', filename)
    
    # Ensure filename isn't too long
    if len(filename) > max_length:
        name, ext = os.path.splitext(filename)
        filename = name[:max_length - len(ext)] + ext
    
    # Ensure filename doesn't start/end with dot or space
    filename = filename.strip('. ')
    
    # Ensure filename is not empty
    if not filename:
        filename = "file"
    
    # Avoid reserved names on Windows
    if platform.system() == "Windows":
        reserved_names = {
            "CON", "PRN", "AUX", "NUL",
            "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
            "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9"
        }
        if filename.upper() in reserved_names:
            filename = "_" + filename
    
    return filename

def load_font(size: int, preferred_font: str = None) -> ImageFont.FreeTypeFont:
    """Loads a system font with fallback support."""
    font_candidates = []
    
    # Add preferred font if specified
    if preferred_font and os.path.isfile(preferred_font):
        font_candidates.append(preferred_font)
    
    # Platform-specific font paths
    if platform.system() == "Windows":
        font_candidates.extend([
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
            r"C:\Windows\Fonts\verdana.ttf",
            r"C:\Windows\Fonts\verdanab.ttf",
            r"C:\Windows\Fonts\tahoma.ttf",
            r"C:\Windows\Fonts\tahomabd.ttf",
        ])
    elif platform.system() == "Darwin":  # macOS
        font_candidates.extend([
            "/Library/Fonts/Arial.ttf",
            "/Library/Fonts/Arial Bold.ttf",
            "/Library/Fonts/Helvetica.ttf",
            "/Library/Fonts/Helvetica Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ])
    else:  # Linux
        font_candidates.extend([
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        ])
    
    # Try each candidate font
    for font_path in font_candidates:
        if os.path.isfile(font_path):
            try:
                return ImageFont.truetype(font_path, size=size)
            except Exception as e:
                print(f"[WARNING] Failed to load font {font_path}: {e}")
                continue
    
    # Ultimate fallback
    print("[WARNING] Using default font (no system fonts available)")
    return ImageFont.load_default()

def get_file_size(path: str) -> int:
    """Get file size in bytes, or 0 if file doesn't exist."""
    try:
        return os.path.getsize(path)
    except OSError:
        return 0

def ensure_directory(directory: str) -> bool:
    """Ensure directory exists, create if necessary."""
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except OSError as e:
        print(f"[ERROR] Failed to create directory {directory}: {e}")
        return False

def cleanup_old_files(directory: str, pattern: str = "*", max_age_hours: int = 24):
    """Clean up old files in directory."""
    try:
        current_time = time.time()
        for file_path in Path(directory).glob(pattern):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > (max_age_hours * 3600):
                    file_path.unlink()
                    print(f"[CLEANUP] Cleaned up old file: {file_path}")
    except Exception as e:
        print(f"[WARNING] Error during cleanup: {e}")

def get_audio_duration(ffmpeg_path: str, audio_path: str) -> float:
    """Get audio duration using ffprobe if available, otherwise ffmpeg."""
    
    # Try ffprobe first (more reliable)
    ffprobe_path = find_ffprobe(ffmpeg_path)
    if ffprobe_path:
        cmd = [
            ffprobe_path,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ]
        try:
            result = subprocess.run(
                cmd, 
                check=True, 
                capture_output=True, 
                text=True,
                timeout=10
            )
            return float(result.stdout.strip())
        except (subprocess.CalledProcessError, ValueError, subprocess.TimeoutExpired):
            pass  # Fall back to ffmpeg method
    
    # Fallback: use ffmpeg (original method)
    try:
        result = subprocess.run(
            [ffmpeg_path, "-i", audio_path],
            capture_output=True, 
            text=True,
            timeout=10
        )
        for line in result.stderr.splitlines():
            if "Duration:" in line:
                duration_str = line.split("Duration:")[1].split(",")[0].strip()
                h, m, s = duration_str.split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)
    except (subprocess.TimeoutExpired, ValueError, IndexError):
        pass
        
    return 0.0

def find_ffprobe(ffmpeg_path: str) -> Optional[str]:
    """Try to find ffprobe executable."""
    # Check if ffprobe is in the same directory as ffmpeg
    ffmpeg_dir = os.path.dirname(ffmpeg_path)
    ffprobe_candidates = [
        os.path.join(ffmpeg_dir, "ffprobe"),
        os.path.join(ffmpeg_dir, "ffprobe.exe"),
        "ffprobe",
        "ffprobe.exe"
    ]
    
    for candidate in ffprobe_candidates:
        try:
            subprocess.run([candidate, "-version"], 
                         capture_output=True, check=True, timeout=5)
            return candidate
        except:
            continue
            
    return None

def get_user_location():
    """Fetch the user's approximate location using a free IP geolocation API."""
    try:
        resp = requests.get("https://ipinfo.io/json", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            city = data.get("city", "")
            country = data.get("country", "")
            return f"{city}, {country}".strip(", ")
    except Exception:
        pass
    return "your country"

# Add missing import for subprocess
import subprocess

# Test functions
def test_utilities():
    """Test the utility functions."""
    print("[EMOJI] Testing utilities...")
    
    # Test safe_filename
    test_names = [
        "Test File Name.jpg",
        "File/With\\Invalid*Chars?.txt",
        "a" * 300 + ".png",  # Very long name
        "CON",  # Windows reserved
        "",  # Empty
    ]
    
    for name in test_names:
        safe = safe_filename(name)
        print(f"  '{name}' -> '{safe}'")
    
    # Test font loading
    font = load_font(24)
    print(f"  Font loaded: {font}")
    
    # Test ffmpeg finding
    ffmpeg = find_ffmpeg()
    print(f"  FFmpeg found: {ffmpeg}")
    
    # Test location
    location = get_user_location()
    print(f"  Location: {location}")

if __name__ == "__main__":
    test_utilities()