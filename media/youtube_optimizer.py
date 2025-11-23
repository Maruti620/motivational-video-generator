"""
Auto Video Editing Module for YouTube Shorts Optimization.
Automatically edits videos to meet YouTube requirements:
- Vertical format: 1080x1920 (9:16 aspect ratio)
- Duration: 15-60 seconds (optimal for Shorts)
- Bitrate: 5-10 Mbps video, 128-256 kbps audio
- Format: MP4 with H.264 codec
- Frame rate: 30-60 FPS
- Audio: AAC stereo at 44.1kHz or 48kHz
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, Dict, Tuple
from config import OUTPUT_DIR, VIDEO_FPS, AUDIO_BITRATE
from utils.helpers import find_ffmpeg, get_audio_duration, find_ffprobe
import json


class YouTubeVideoOptimizer:
    """Optimize videos for YouTube Shorts requirements."""
    
    # YouTube Shorts Requirements
    YOUTUBE_WIDTH = 1080
    YOUTUBE_HEIGHT = 1920
    YOUTUBE_ASPECT_RATIO = 9 / 16  # Vertical
    MIN_DURATION = 15  # seconds
    MAX_DURATION = 60  # seconds
    OPTIMAL_BITRATE = "6000k"  # 6 Mbps for quality
    AUDIO_BITRATE = "192k"
    SAMPLE_RATE = "48000"
    
    def __init__(self):
        self.ffmpeg_path = find_ffmpeg()
        if not self.ffmpeg_path:
            raise RuntimeError("[ERROR] FFmpeg not found. Cannot optimize videos.")
    
    def optimize_video(
        self,
        input_path: str,
        output_path: str,
        target_duration: Optional[int] = None,
        auto_crop: bool = True,
        add_padding: bool = True
    ) -> bool:
        """
        Optimize video for YouTube Shorts.
        
        Args:
            input_path: Path to input video
            output_path: Path to output optimized video
            target_duration: Target duration in seconds (15-60); if None, auto-detect
            auto_crop: Automatically crop to 9:16 aspect ratio
            add_padding: Add padding if video doesn't match aspect ratio
        
        Returns:
            True if optimization successful, False otherwise
        """
        
        if not os.path.exists(input_path):
            print(f"[ERROR] Input video not found: {input_path}")
            return False
        
        print(f"\n[OPTIMIZE] Starting YouTube Shorts optimization")
        print(f"[INPUT] {os.path.basename(input_path)}")
        
        # Get video properties
        props = self._probe_video(input_path)
        if not props:
            print("[ERROR] Could not read video properties")
            return False
        
        print(f"[INFO] Original: {props['width']}x{props['height']}, {props['duration']:.1f}s, {props['fps']:.1f}fps")
        
        # Determine target duration
        if target_duration is None:
            target_duration = self._calculate_optimal_duration(props['duration'])
        
        if target_duration < self.MIN_DURATION or target_duration > self.MAX_DURATION:
            print(f"[WARNING] Duration {target_duration}s outside YouTube limits ({self.MIN_DURATION}-{self.MAX_DURATION}s)")
            target_duration = min(max(target_duration, self.MIN_DURATION), self.MAX_DURATION)
        
        # Create optimization command
        cmd = self._build_optimization_command(
            input_path,
            output_path,
            props,
            target_duration,
            auto_crop,
            add_padding
        )
        
        # Execute optimization
        print(f"[ENCODE] Encoding optimized video ({target_duration}s)...")
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout
            )
            
            # Verify output
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                output_props = self._probe_video(output_path)
                if output_props:
                    size_mb = os.path.getsize(output_path) / (1024 * 1024)
                    print(f"[OK] Optimization complete!")
                    print(f"[OUTPUT] {output_props['width']}x{output_props['height']}, {output_props['duration']:.1f}s, {size_mb:.1f}MB")
                    print(f"[STATUS] ✅ YouTube Shorts optimized")
                    return True
            
            print("[ERROR] Output file not created or is empty")
            return False
            
        except subprocess.TimeoutExpired:
            print("[ERROR] Encoding timed out")
            return False
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] FFmpeg error: {e.stderr[:200]}")
            return False
        except Exception as e:
            print(f"[ERROR] Optimization failed: {e}")
            return False
    
    def _probe_video(self, video_path: str) -> Optional[Dict]:
        """Get video properties using ffprobe."""
        try:
            # Prefer ffprobe JSON output for reliable parsing
            ffprobe = find_ffprobe(self.ffmpeg_path)
            if ffprobe:
                cmd = [
                    ffprobe,
                    "-v", "error",
                    "-print_format", "json",
                    "-show_format",
                    "-show_streams",
                    video_path
                ]
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                data = json.loads(result.stdout or result.stderr or "{}")

                # duration
                duration = 0.0
                try:
                    duration = float(data.get("format", {}).get("duration", 0.0))
                except (ValueError, TypeError):
                    duration = 0.0

                # find first video stream
                width = 1920
                height = 1080
                fps = 30.0
                streams = data.get("streams", []) or []
                for s in streams:
                    if s.get("codec_type") == "video":
                        try:
                            width = int(s.get("width", width))
                            height = int(s.get("height", height))
                        except (TypeError, ValueError):
                            pass

                        # fps can be in avg_frame_rate or r_frame_rate as '30000/1001'
                        fps_str = s.get("avg_frame_rate") or s.get("r_frame_rate")
                        if fps_str and isinstance(fps_str, str) and "/" in fps_str:
                            num, den = fps_str.split("/")
                            try:
                                fps = float(num) / float(den) if float(den) != 0 else fps
                            except Exception:
                                pass
                        else:
                            try:
                                fps = float(fps_str)
                            except Exception:
                                pass

                        break

                return {
                    "duration": duration,
                    "width": width,
                    "height": height,
                    "fps": fps,
                    "aspect_ratio": (width / height) if height > 0 else (16/9)
                }

        except Exception as e:
            print(f"[WARNING] Could not probe video: {e}")
            return None
    
    def _calculate_optimal_duration(self, original_duration: float) -> int:
        """Calculate optimal duration for YouTube Shorts (15-60s)."""
        if original_duration <= self.MIN_DURATION:
            return self.MIN_DURATION
        elif original_duration <= self.MAX_DURATION:
            return int(original_duration)
        else:
            # For longer videos, try to fit within optimal range
            return self.MAX_DURATION
    
    def _build_optimization_command(
        self,
        input_path: str,
        output_path: str,
        props: Dict,
        target_duration: int,
        auto_crop: bool,
        add_padding: bool
    ) -> list:
        """Build FFmpeg command for optimization."""
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        # Calculate scaling/cropping
        input_ratio = props['aspect_ratio']
        target_ratio = self.YOUTUBE_ASPECT_RATIO
        
        scale_filter = self._build_scale_filter(
            props['width'],
            props['height'],
            input_ratio,
            target_ratio,
            auto_crop,
            add_padding
        )
        
        # Build complete filter chain
        filter_complex = f"{scale_filter},fps={VIDEO_FPS}"
        
        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-vf", filter_complex,
            "-c:v", "libx264",
            "-preset", "fast",  # Balance speed and quality
            "-b:v", self.OPTIMAL_BITRATE,
            "-maxrate", "10000k",
            "-bufsize", "20000k",
            "-c:a", "aac",
            "-b:a", self.AUDIO_BITRATE,
            "-ar", self.SAMPLE_RATE,
            "-ac", "2",  # Stereo
            "-pix_fmt", "yuv420p",  # YUV420 for compatibility
            "-t", str(target_duration),  # Limit to target duration
            "-y",  # Overwrite output
            output_path
        ]
        
        return cmd
    
    def _build_scale_filter(
        self,
        input_width: int,
        input_height: int,
        input_ratio: float,
        target_ratio: float,
        auto_crop: bool,
        add_padding: bool
    ) -> str:
        """Build scale/crop/pad filter for aspect ratio conversion."""
        
        # If already correct aspect ratio, just scale
        if abs(input_ratio - target_ratio) < 0.01:
            return f"scale={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:force_original_aspect_ratio=decrease,pad={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black"
        
        # Input is wider than target (landscape to portrait)
        if input_ratio > target_ratio:
            if auto_crop:
                # Crop to target ratio first, then scale
                crop_height = int(input_width / target_ratio)
                return f"crop={input_width}:{crop_height}:(0):(ih-{crop_height})/2,scale={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:force_original_aspect_ratio=decrease"
            elif add_padding:
                # Scale then pad
                return f"scale={self.YOUTUBE_WIDTH}:{int(self.YOUTUBE_WIDTH / input_ratio)},pad={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black"
        
        # Input is taller than target (already portrait-ish)
        else:
            if add_padding:
                # Pad to target ratio
                return f"scale={int(self.YOUTUBE_HEIGHT * input_ratio)}:{self.YOUTUBE_HEIGHT},pad={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black"
            elif auto_crop:
                # Crop excess height
                crop_width = int(self.YOUTUBE_HEIGHT * input_ratio)
                return f"crop={crop_width}:{self.YOUTUBE_HEIGHT}:(iw-{crop_width})/2:(0),scale={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}"
        
        # Fallback: scale to fit with padding
        return f"scale={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:force_original_aspect_ratio=decrease,pad={self.YOUTUBE_WIDTH}:{self.YOUTUBE_HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black"


def auto_edit_for_youtube(
    video_path: str,
    output_folder: Optional[str] = None
) -> Optional[str]:
    """
    Automatically edit a video to meet YouTube Shorts requirements.
    
    Args:
        video_path: Path to input video
        output_folder: Where to save optimized video (defaults to output/optimized/)
    
    Returns:
        Path to optimized video if successful, None otherwise
    """
    
    if output_folder is None:
        output_folder = str(Path(OUTPUT_DIR) / "optimized")
    
    os.makedirs(output_folder, exist_ok=True)
    
    # Generate output filename
    input_name = Path(video_path).stem
    output_path = str(Path(output_folder) / f"{input_name}_youtube.mp4")
    
    # Create optimizer and process
    try:
        optimizer = YouTubeVideoOptimizer()
        if optimizer.optimize_video(video_path, output_path):
            return output_path
    except Exception as e:
        print(f"[ERROR] Auto-edit failed: {e}")
    
    return None


# Example usage
if __name__ == "__main__":
    print("\n" + "="*70)
    print("YOUTUBE SHORTS AUTO VIDEO OPTIMIZER")
    print("="*70)
    
    # Find a video to optimize
    video_folder = Path(OUTPUT_DIR) / "videos"
    if video_folder.exists():
        videos = list(video_folder.glob("*.mp4"))
        if videos:
            input_video = str(videos[0])
            print(f"\nOptimizing: {Path(input_video).name}")
            
            optimized = auto_edit_for_youtube(input_video)
            if optimized:
                print(f"\n✅ Optimized video ready!")
                print(f"   Location: {optimized}")
                print(f"   Upload to YouTube Shorts")
            else:
                print("\n❌ Optimization failed")
        else:
            print("No videos found. Generate videos first with: python main.py")
    else:
        print(f"Videos folder not found: {video_folder}")
        print("Generate videos first with: python main.py --mode single")
