import os
import time
import hashlib
import json
import logging
import traceback
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from pathlib import Path

# Import modules
from quotes.quote_sources import get_quote, get_quote_with_metadata, Quote
from media.images import get_background_image, create_quote_image
from media.audio import create_tts, get_background_music
from media.video import mix_audio_and_make_video
from media.youtube_optimizer import auto_edit_for_youtube
from seo.metadata import generate_seo_meta
from youtube.uploader import upload_video_with_metadata, validate_youtube_credentials
from utils.helpers import safe_filename, ensure_directory, cleanup_old_files
from config import (
    OUTPUT_DIR, USE_YOUTUBE_UPLOAD, DEFAULT_LANGUAGE, 
    DEBUG_MODE, LOG_LEVEL, ENABLE_CLEANUP, CLEANUP_MAX_AGE_HOURS,
    MIN_VIDEO_DURATION, MAX_VIDEO_DURATION
)

# =========================
# Logging Setup
# =========================
def setup_logging():
    """Configure logging for the application."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"video_generator_{datetime.now().strftime('%Y%m%d')}.log"
    
    # Create stream handler with UTF-8 encoding for Windows compatibility
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            stream_handler
        ]
    )

# =========================
# Statistics Tracking
# =========================
class VideoStatistics:
    """Track video generation statistics."""
    
    def __init__(self):
        self.videos_created = 0
        self.videos_uploaded = 0
        self.errors = 0
        self.start_time = datetime.now()
        self.last_success_time = None
        
    def increment_videos(self, uploaded: bool = False):
        """Increment video counters."""
        self.videos_created += 1
        if uploaded:
            self.videos_uploaded += 1
        self.last_success_time = datetime.now()
        
    def increment_errors(self):
        """Increment error counter."""
        self.errors += 1
        
    def get_stats(self) -> Dict[str, Any]:
        """Get current statistics."""
        uptime = datetime.now() - self.start_time
        return {
            "videos_created": self.videos_created,
            "videos_uploaded": self.videos_uploaded,
            "errors": self.errors,
            "uptime_hours": round(uptime.total_seconds() / 3600, 2),
            "success_rate": round(self.videos_created / max(self.videos_created + self.errors, 1) * 100, 1),
            "last_success": self.last_success_time.isoformat() if self.last_success_time else "Never"
        }

# Global statistics
stats = VideoStatistics()

# =========================
# Directory Management
# =========================
def ensure_output_directories() -> bool:
    """Create all necessary directories with proper permissions."""
    directories = [
        OUTPUT_DIR,
        OUTPUT_DIR / "videos",
        OUTPUT_DIR / "audio", 
        OUTPUT_DIR / "images",
        OUTPUT_DIR / "metadata"
    ]
    
    for directory in directories:
        if not ensure_directory(str(directory)):
            logging.error(f"Failed to create directory: {directory}")
            return False
            
    logging.info(f"[OK] All output directories ready in: {OUTPUT_DIR}")
    return True

# =========================
# Single Video Generation
# =========================
def process_single_video(language: str = DEFAULT_LANGUAGE, category: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Generate a single motivational video with full pipeline.
    
    Returns:
        Dictionary with video metadata and paths, or None if failed
    """
    logging.info("[START] Starting video generation pipeline...")
    
    # Step 1: Get Quote
    try:
        # Pass category through to the quote fetcher (if provided)
        quote_obj = get_quote_with_metadata(category)
        quote, author = quote_obj.text, quote_obj.author
        logging.info(f'[QUOTE] Quote: "{quote}" - {author} (from {quote_obj.source})')
    except Exception as e:
        logging.error(f"[ERROR] Failed to get quote: {e}")
        stats.increment_errors()
        return None

    # Step 2/3: Generate multiple background + quote images (5 slides)
    image_paths: List[Path] = []
    seen_hashes = set()
    num_images = 8
    for i in range(num_images):
        attempt = 0
        max_attempts = 6
        created = False
        while attempt < max_attempts and not created:
            bg_path = OUTPUT_DIR / "images" / f"bg_{int(time.time())}_{i}_{attempt}.jpg"
            try:
                if not get_background_image(str(bg_path)):
                    logging.warning(f"[WARNING] Background image generation failed for slide {i} attempt {attempt}")
                    attempt += 1
                    time.sleep(0.2)
                    continue
                logging.info(f"[OK] Background image created for slide {i} attempt {attempt}")
            except Exception as e:
                logging.warning(f"[WARNING] Background image failed for slide {i} attempt {attempt}: {e}")
                attempt += 1
                time.sleep(0.2)
                continue

            # Create quote image on top of the background
            quote_img_path = OUTPUT_DIR / "images" / f"quote_{int(time.time())}_{i}_{attempt}.jpg"
            try:
                if not create_quote_image(str(bg_path), quote, author, language, str(quote_img_path)):
                    logging.warning(f"[WARNING] Quote image creation failed for slide {i} attempt {attempt}")
                    # remove background file to avoid clutter
                    try:
                        os.remove(bg_path)
                    except Exception:
                        pass
                    attempt += 1
                    time.sleep(0.2)
                    continue

                # Compute hash to ensure uniqueness
                h = hashlib.sha256()
                with open(quote_img_path, 'rb') as fh:
                    while True:
                        chunk = fh.read(8192)
                        if not chunk:
                            break
                        h.update(chunk)
                digest = h.hexdigest()
                if digest in seen_hashes:
                    logging.info(f"[INFO] Duplicate image detected for slide {i} attempt {attempt}, retrying")
                    # remove duplicate file(s)
                    try:
                        os.remove(quote_img_path)
                        os.remove(bg_path)
                    except Exception:
                        pass
                    attempt += 1
                    time.sleep(0.2)
                    continue

                # Unique image confirmed
                seen_hashes.add(digest)
                logging.info(f"[OK] Quote image created for slide {i} (attempt {attempt})")
                image_paths.append(quote_img_path)
                created = True
            except Exception as e:
                logging.warning(f"[WARNING] Quote image failed for slide {i} attempt {attempt}: {e}")
                try:
                    os.remove(bg_path)
                except Exception:
                    pass
                attempt += 1
                time.sleep(0.2)
                continue

        if not created:
            logging.warning(f"[WARNING] Could not create unique image for slide {i} after {max_attempts} attempts")

    if not image_paths:
        logging.error("[ERROR] No quote images could be created")
        stats.increment_errors()
        return None

    # Step 4: Generate Text-to-Speech with closing CTA
    voice_path = OUTPUT_DIR / "audio" / f"voice_{safe_filename(author)}_{int(time.time())}.mp3"
    try:
        # Add closing message to the quote
        full_text = f"{quote}. —. "
        if not create_tts(full_text, author, str(voice_path)):
            logging.error("[ERROR] TTS generation failed")
            stats.increment_errors()
            return None
        logging.info("[OK] Voice audio generated (with like/subscribe CTA)")
    except Exception as e:
        logging.error(f"[ERROR] TTS failed: {e}")
        stats.increment_errors()
        return None

    # Step 5: Get Background Music
    music_path = OUTPUT_DIR / "audio" / f"music_{int(time.time())}.mp3"
    music_file = get_background_music(str(music_path))
    if music_file:
        logging.info("[OK] Background music selected")
    else:
        logging.info("[INFO] No background music available")
        music_file = None

    # Step 6: Create Final Video
    video_filename = f"motivational_{safe_filename(author)}_{int(time.time())}.mp4"
    video_path = OUTPUT_DIR / "videos" / video_filename
    
    try:
        # Pass list of slide images to the video composer
        image_strs = [str(p) for p in image_paths]
        if not mix_audio_and_make_video(image_strs, str(voice_path), music_file, str(video_path)):
            logging.error("[ERROR] Video creation failed")
            stats.increment_errors()
            return None
        logging.info(f"[OK] Video created: {video_filename}")
    except Exception as e:
        logging.error(f"[ERROR] Video creation failed: {e}")
        stats.increment_errors()
        return None

    # Step 6.5: Auto-optimize for YouTube Shorts (NEW!)
    optimized_video_path = None
    try:
        logging.info("[OPTIMIZE] Auto-optimizing video for YouTube Shorts...")
        optimized_video_path = auto_edit_for_youtube(str(video_path))
        if optimized_video_path:
            logging.info(f"[OK] Video optimized: {Path(optimized_video_path).name}")
            # Use optimized version for upload
            video_path = Path(optimized_video_path)
        else:
            logging.warning("[WARNING] YouTube optimization failed, using original video")
    except Exception as e:
        logging.warning(f"[WARNING] YouTube optimization error: {e}, using original video")

    # Step 7: Generate SEO Metadata
    try:
        meta = generate_seo_meta(quote, author, language)
        logging.info("[OK] SEO metadata generated")
    except Exception as e:
        logging.error(f"[ERROR] SEO metadata generation failed: {e}")
        meta = {
            "title": f"{quote[:50]}... - {author}",
            "description": f"\"{quote}\" - {author}",
            "tags": ["motivation", "inspiration", "quotes"],
            "keywords": ["motivation", "inspiration"],
            "song": "Unknown"
        }

    # Step 8: Save Metadata
    metadata_path = OUTPUT_DIR / "metadata" / f"meta_{int(time.time())}.json"
    try:
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump({
                "quote": quote,
                "author": author,
                "language": language,
                "video_path": str(video_path),
                "generated_at": datetime.now().isoformat(),
                "seo_metadata": meta
            }, f, indent=2, ensure_ascii=False)
        logging.info("[OK] Metadata saved")
    except Exception as e:
        logging.error(f"[ERROR] Failed to save metadata: {e}")

    # Step 9: Upload to YouTube (if enabled)
    video_id = None
    if USE_YOUTUBE_UPLOAD:
        try:
            logging.info(f"[UPLOAD] Preparing to upload file: {video_path}")
            video_id = upload_video_with_metadata(str(video_path), meta)
            if video_id:
                logging.info(f"[OK] Video uploaded to YouTube: {video_id}")
            else:
                logging.error("[ERROR] YouTube upload failed")
        except Exception as e:
            logging.error(f"[ERROR] YouTube upload failed: {e}")

    # Update statistics
    stats.increment_videos(uploaded=bool(video_id))
    
    return {
        "video_path": str(video_path),
        "video_id": video_id,
        "metadata": meta,
        "quote": quote,
        "author": author,
        "language": language
    }

# =========================
# Countdown with Progress
# =========================
def countdown(seconds: int, message: str = "Next video in"):
    """Display a countdown with progress bar and reverse timer."""
    for remaining in range(seconds, 0, -1):
        mins, secs = divmod(remaining, 60)
        hours, mins = divmod(mins, 60)
        
        if hours > 0:
            time_display = f"{hours:02d}:{mins:02d}:{secs:02d}"
        else:
            time_display = f"{mins:02d}:{secs:02d}"
        
        # Calculate progress
        progress = (seconds - remaining) / seconds
        bar_length = 30
        filled = int(bar_length * progress)
        bar = "=" * filled + "-" * (bar_length - filled)
        
        # Display reverse countdown: show remaining time prominently
        print(f"\r[COUNTDOWN] {message} | {time_display} remaining | [{bar}] {progress:.1%}", end="", flush=True)
        time.sleep(1)
    
    print("\r[RUN] Starting next video generation..." + " " * 50)

# =========================
# System Health Check
# =========================
def system_health_check() -> bool:
    """Check if all system dependencies are available."""
    logging.info("[CONFIG] Running system health check...")
    
    checks = []
    
    # Check output directories
    checks.append(("Output directories", ensure_output_directories()))
    
    # Check YouTube credentials if upload is enabled
    if USE_YOUTUBE_UPLOAD:
        checks.append(("YouTube authentication", validate_youtube_credentials()))
    
    # Check FFmpeg
    from utils.helpers import find_ffmpeg
    ffmpeg_path = find_ffmpeg()
    checks.append(("FFmpeg", ffmpeg_path is not None))
    
    # Report results
    all_ok = True
    for check_name, check_result in checks:
        status = "[OK]" if check_result else "[ERROR]"
        logging.info(f"  {status} {check_name}")
        if not check_result:
            all_ok = False
    
    if all_ok:
        logging.info("All system checks passed!")
    else:
        logging.warning("[WARNING] Some system checks failed. Video generation may not work properly.")
    
    return all_ok

# =========================
# Main Execution Modes
# =========================
def single_video_mode(language: str = DEFAULT_LANGUAGE, category: Optional[str] = None):
    """Generate a single video and exit."""
    print("[START] Single Video Mode")
    print("=" * 50)
    
    result = process_single_video(language, category)
    if result:
        print(f"\n[OK] Video created successfully!")
        print(f"[OK] Location: {result['video_path']}")
        if result['video_id']:
            print(f"[OK] YouTube: https://youtu.be/{result['video_id']}")
    else:
        print("\n[ERROR] Video creation failed!")
    
    # Show statistics
    print(f"\n[OK] Session Stats: {stats.videos_created} video(s) created")

def auto_loop_mode(interval_hours: int = 1, max_videos: Optional[int] = None):
    """Run in continuous auto-generation mode."""
    print(f"[START] Auto Video Creator Started")
    print(f"[COUNTDOWN] Interval: Every {interval_hours} hour(s)")
    print(f"[TARGET] Target: {max_videos or 'Unlimited'} videos")
    print("=" * 50)
    
    interval_seconds = interval_hours * 1800
    videos_generated = 0
    
    # Initial health check
    if not system_health_check():
        logging.warning("Proceeding with failed health check...")
    
    try:
        while True:
            # Check if we've reached the maximum video count
            if max_videos and videos_generated >= max_videos:
                logging.info(f"[TARGET] Reached target of {max_videos} videos. Stopping.")
                break
                
            logging.info(f"[START] Starting video #{videos_generated + 1}")
            
            try:
                result = process_single_video()
                if result:
                    videos_generated += 1
                    logging.info(f"[OK] Successfully generated video #{videos_generated}")
                    
                    # Show current statistics
                    current_stats = stats.get_stats()
                    logging.info(f"[OK] Total: {current_stats['videos_created']} videos, "
                               f"Success: {current_stats['success_rate']}%")
                
            except Exception as e:
                logging.error(f"[ERROR] Video generation failed: {e}")
                if DEBUG_MODE:
                    logging.error(traceback.format_exc())
                stats.increment_errors()
            
            # Cleanup old files
            if ENABLE_CLEANUP:
                cleanup_old_files(str(OUTPUT_DIR), max_age_hours=CLEANUP_MAX_AGE_HOURS)
            
            # Wait for next iteration (unless we've reached the max)
            if not (max_videos and videos_generated >= max_videos):
                logging.info(f"[COUNTDOWN] Waiting {interval_hours} hour(s) until next video...")
                countdown(interval_seconds, "Next video in")
                print()  # New line after countdown
            
    except KeyboardInterrupt:
        logging.info("[INFO] Received interrupt signal. Shutting down gracefully...")
    
    finally:
        # Final statistics
        final_stats = stats.get_stats()
        logging.info("[OK] Final Statistics:")
        logging.info(f"   Videos Created: {final_stats['videos_created']}")
        logging.info(f"   Videos Uploaded: {final_stats['videos_uploaded']}")
        logging.info(f"   Errors: {final_stats['errors']}")
        logging.info(f"   Success Rate: {final_stats['success_rate']}%")
        logging.info(f"   Total Uptime: {final_stats['uptime_hours']} hours")
        logging.info("[INFO] Auto Video Creator stopped gracefully")

# =========================
# Command Line Interface
# =========================
def main():
    """Main entry point with command line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Motivational Video Generator")
    parser.add_argument(
        "--mode", 
        choices=["single", "auto"], 
        default="auto",
        help="Operation mode: single video or auto loop (default: auto)"
    )
    parser.add_argument(
        "--interval", 
        type=int, 
        default=1,
        help="Hours between videos in auto mode (default: 1)"
    )
    parser.add_argument(
        "--max-videos", 
        type=int, 
        help="Maximum number of videos to generate in auto mode"
    )
    parser.add_argument(
        "--language", 
        choices=["english", "hindi", "kannada"], 
        default=DEFAULT_LANGUAGE,
        help="Language for quotes and text (default: english)"
    )
    parser.add_argument(
        "--category",
        dest="category",
        help="Optional quote category/theme (e.g. self_improvement, goal_setting, overcoming_challenges)",
    )
    parser.add_argument(
        "--debug", 
        action="store_true",
        help="Enable debug mode with verbose logging"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    # Set debug mode if specified
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logging.debug("[DEBUG] Debug mode enabled")
    
    print("[START] Motivational Video Generator")
    print("=" * 40)
    
    try:
        if args.mode == "single":
            # Pass category into single mode (category may be None)
            single_video_mode(args.language, args.category)
        else:
            auto_loop_mode(args.interval, args.max_videos)
            
    except Exception as e:
        logging.error(f"[FATAL] Fatal error: {e}")
        if DEBUG_MODE or args.debug:
            logging.error(traceback.format_exc())
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())