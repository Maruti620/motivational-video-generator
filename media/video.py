import os
import subprocess
import tempfile
import shutil
from typing import Optional, List
from pathlib import Path
from config import OUTPUT_DIR, VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, AUDIO_BITRATE
from config import DEFAULT_MUSIC_VOLUME, DEFAULT_VOICE_VOLUME, AUDIO_SAMPLE_RATE, AUDIO_CHANNELS
from utils.helpers import find_ffmpeg, get_audio_duration

class VideoComposer:
    def __init__(self):
        self.temp_dirs = []

    def mix_audio_and_make_video(
        self,
        image_path: str, 
        voice_path: str, 
        music_path: Optional[str], 
        output_video_path: str,
        music_volume: float = DEFAULT_MUSIC_VOLUME,
        voice_volume: float = DEFAULT_VOICE_VOLUME
    ) -> bool:
        """
        Combines image + voice + optional music into final MP4 using ffmpeg.
        """
        ffmpeg_path = find_ffmpeg()
        if not ffmpeg_path:
            print("[ERROR] ffmpeg not found. Set DEFAULT_FFMPEG_PATH or add to PATH.")
            return False

        # Validate input files
        if not self.validate_input_files(image_path, voice_path, music_path):
            return False

        # Create temporary directory with context manager
        with tempfile.TemporaryDirectory(prefix="video_gen_", dir=OUTPUT_DIR) as tmp_dir:
            try:
                # Prepare audio files
                voice_wav = os.path.join(tmp_dir, "voice.wav")
                mixed_audio = os.path.join(tmp_dir, "mixed.aac")
                
                # Convert voice to standardized format
                if not self.convert_audio(ffmpeg_path, voice_path, voice_wav, 
                                       channels=AUDIO_CHANNELS, sample_rate=AUDIO_SAMPLE_RATE):
                    return False

                # Mix with background music if available
                if music_path:
                    music_wav = os.path.join(tmp_dir, "music.wav")
                    if not self.convert_audio(ffmpeg_path, music_path, music_wav,
                                           channels=AUDIO_CHANNELS, sample_rate=AUDIO_SAMPLE_RATE):
                        return False
                    
                    if not self.mix_audio_tracks(ffmpeg_path, voice_wav, music_wav, 
                                              mixed_audio, voice_volume, music_volume):
                        return False
                    print("[AUDIO] Mixed voice + background music")
                else:
                    # Just convert voice to final format (use already-converted voice_wav)
                    if not self.convert_audio(ffmpeg_path, voice_wav, mixed_audio,
                       codec="aac", bitrate=AUDIO_BITRATE):
                        return False
                    print("[VOICE] Using voice-only audio (no background music)")

                # Create final video
                if not self.create_video(ffmpeg_path, image_path, mixed_audio, 
                                      output_video_path):
                    return False

                print(f"[OK] Video created successfully: {output_video_path}")
                return True

            except Exception as e:
                print(f"[ERROR] Video creation failed: {e}")
                return False

    def validate_input_files(self, image_path: str, voice_path: str, music_path: Optional[str]) -> bool:
        """Validate that all required input files exist."""
        if not os.path.exists(image_path):
            print(f"[ERROR] Image file not found: {image_path}")
            return False
            
        if not os.path.exists(voice_path):
            print(f"[ERROR] Voice file not found: {voice_path}")
            return False
            
        if music_path and not os.path.exists(music_path):
            print(f"[ERROR] Music file not found: {music_path}")
            return False
            
        # Check file sizes
        if os.path.getsize(voice_path) == 0:
            print("[ERROR] Voice file is empty")
            return False
            
        if os.path.getsize(image_path) == 0:
            print("[ERROR] Image file is empty")
            return False
            
        return True

    def convert_audio(
        self, 
        ffmpeg_path: str, 
        input_path: str, 
        output_path: str, 
        channels: int = AUDIO_CHANNELS,
        sample_rate: int = AUDIO_SAMPLE_RATE,
        codec: Optional[str] = None,
        bitrate: Optional[str] = None
    ) -> bool:
        """Convert audio file to standardized format."""
        cmd = [
            ffmpeg_path, "-y", "-i", input_path,
            "-ac", str(channels),
            "-ar", str(sample_rate),
            "-vn"  # No video
        ]
        
        if codec:
            cmd.extend(["-c:a", codec])
        else:
            cmd.extend(["-f", "wav"])  # Default to WAV
            
        if bitrate:
            cmd.extend(["-b:a", bitrate])
            
        cmd.append(output_path)
        
        try:
            result = subprocess.run(
                cmd, 
                check=True, 
                capture_output=True, 
                text=True,
                timeout=30  # 30 second timeout
            )
            return True
        except subprocess.TimeoutExpired:
            print(f"[ERROR] Audio conversion timed out: {input_path}")
            return False
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Audio conversion failed: {e.stderr}")
            return False

    def mix_audio_tracks(
        self,
        ffmpeg_path: str,
        voice_path: str,
        music_path: str,
        output_path: str,
        voice_volume: float = DEFAULT_VOICE_VOLUME,
        music_volume: float = DEFAULT_MUSIC_VOLUME
    ) -> bool:
        """Mix voice and music tracks with volume adjustment."""
        
        # Get voice duration to match music length
        voice_duration = get_audio_duration(ffmpeg_path, voice_path)
        if voice_duration <= 0:
            print("[ERROR] Could not determine voice duration")
            return False

        # Enforce minimum 30 second video duration
        MIN_VIDEO_DURATION = 30
        if voice_duration < MIN_VIDEO_DURATION:
            voice_duration = MIN_VIDEO_DURATION
            print(f"[INFO] Extending audio to {MIN_VIDEO_DURATION}s (from short quote)")

        # Build filter complex for mixing
        filter_complex = (
            f"[0:a]volume={voice_volume}[a0];"
            f"[1:a]volume={music_volume},aloop=loop=-1:size=2e+9[a1];"
            f"[a0][a1]amix=inputs=2:duration=shortest:dropout_transition=0[aout]"
        )
        
        cmd = [
            ffmpeg_path, "-y",
            "-i", voice_path,
            "-i", music_path,
            "-filter_complex", filter_complex,
            "-map", "[aout]",
            "-t", f"{voice_duration:.3f}",
            "-c:a", "aac",
            "-b:a", AUDIO_BITRATE,
            output_path
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=60  # 60 second timeout for mixing
            )
            return True
        except subprocess.TimeoutExpired:
            print("[ERROR] Audio mixing timed out")
            return False
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Audio mixing failed: {e.stderr}")
            return False

    def create_video(
        self,
        ffmpeg_path: str,
        image_path: str,
        audio_path: str,
        output_path: str
    ) -> bool:
        """Create video from image and audio."""
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        cmd = [
            ffmpeg_path, "-y",
            "-loop", "1",
            "-i", os.path.abspath(image_path),
            "-i", os.path.abspath(audio_path),
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-vf", f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:flags=lanczos",
            "-r", str(VIDEO_FPS),
            "-pix_fmt", "yuv420p",
            "-c:a", "copy",  # Copy already encoded audio
            "-shortest",
            "-movflags", "+faststart",  # Enable streaming
            "-fflags", "+genpts",
            os.path.abspath(output_path)
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=120  # 2 minute timeout for video creation
            )
            return True
        except subprocess.TimeoutExpired:
            print("[ERROR] Video creation timed out")
            return False
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Video creation failed: {e.stderr}")
            # Log the full command for debugging
            print(f"[CONFIG] Failed command: {' '.join(cmd)}")
            return False

# Global video composer instance
_video_composer = VideoComposer()

# Legacy function for backward compatibility
def mix_audio_and_make_video(image_path: str, voice_path: str, music_path: Optional[str], output_video_path: str) -> bool:
    """Legacy function for video composition."""
    return _video_composer.mix_audio_and_make_video(image_path, voice_path, music_path, output_video_path)

# Utility function to verify video file
def verify_video_file(video_path: str, min_duration: float = 1.0) -> bool:
    """Verify that the video file was created successfully."""
    if not os.path.exists(video_path):
        return False
        
    if os.path.getsize(video_path) == 0:
        return False
        
    # Check duration if ffmpeg is available
    ffmpeg_path = find_ffmpeg()
    if ffmpeg_path:
        duration = get_audio_duration(ffmpeg_path, video_path)
        if duration < min_duration:
            print(f"[WARNING] Video duration too short: {duration:.2f}s")
            return False
            
    return True

# Cleanup function
def cleanup_tmp(tmp_dir: str):
    """Deletes temporary audio files."""
    try:
        for f in os.listdir(tmp_dir):
            os.remove(os.path.join(tmp_dir, f))
        os.rmdir(tmp_dir)
    except Exception:
        pass

# Duration probing function
def probe_duration(ffmpeg_path: str, path: str) -> float:
    """Extracts duration from media file using ffmpeg."""
    p = subprocess.run([ffmpeg_path, "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for line in p.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            hh, mm, ss = part.split(":")
            return int(hh) * 3600 + int(mm) * 60 + float(ss)
    return 0.0