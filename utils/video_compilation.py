"""
Video compilation utility for creating longer videos from multiple short clips.
Concatenates 5-10 minute long-form videos by repeating or combining existing short videos.
For analysis purposes only.
"""

import os
import subprocess
import random
from pathlib import Path
from typing import List, Optional
from config import OUTPUT_DIR, VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, AUDIO_BITRATE, MUSIC_DIR
from utils.helpers import find_ffmpeg, get_audio_duration


def create_compilation_video(
    input_video_paths: List[str],
    output_path: str,
    target_duration_minutes: int = 7,
    music_folder: Optional[str] = None,
    music_volume: float = 0.6,
    repeat_videos: bool = True
) -> bool:
    """
    Create a long-form compilation video from multiple short videos.
    
    Args:
        input_video_paths: List of paths to short video clips to compile
        output_path: Path where the compilation video will be saved
        target_duration_minutes: Desired video length in minutes (5-10 recommended)
        music_folder: Folder containing background music files (uses MUSIC_DIR if None)
        music_volume: Volume level for background music (0.0-1.0)
        repeat_videos: If True, repeat videos to reach target duration; if False, use only provided videos
    
    Returns:
        True if compilation created successfully, False otherwise
    """
    
    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        print("[ERROR] FFmpeg not found. Cannot create compilation.")
        return False
    
    # Validate input videos exist
    valid_videos = []
    for video_path in input_video_paths:
        if os.path.exists(video_path) and os.path.getsize(video_path) > 0:
            valid_videos.append(video_path)
        else:
            print(f"[WARNING] Input video not found or empty: {video_path}")
    
    if not valid_videos:
        print("[ERROR] No valid input videos provided")
        return False
    
    print(f"[COMPILE] Using {len(valid_videos)} valid input video(s)")
    
    # Convert target duration to seconds
    target_seconds = target_duration_minutes * 60
    print(f"[COMPILE] Target duration: {target_duration_minutes} minutes ({target_seconds}s)")
    
    # Build concatenation list: repeat videos if needed to reach target duration
    concat_list = []
    total_duration = 0
    
    if repeat_videos:
        # Calculate total duration of input videos
        input_total = 0
        for video_path in valid_videos:
            dur = get_audio_duration(ffmpeg_path, video_path)
            if dur > 0:
                input_total += dur
        
        print(f"[COMPILE] Total input videos duration: {input_total:.1f}s")
        
        # Repeat videos to reach target duration
        repeats_needed = int((target_seconds / input_total) + 1) if input_total > 0 else 1
        print(f"[COMPILE] Will repeat videos {repeats_needed} time(s)")
        
        for _ in range(repeats_needed):
            for video_path in valid_videos:
                concat_list.append(video_path)
                dur = get_audio_duration(ffmpeg_path, video_path)
                if dur > 0:
                    total_duration += dur
                if total_duration >= target_seconds:
                    break
            if total_duration >= target_seconds:
                break
    else:
        # Use provided videos only once, in order
        concat_list = valid_videos
        for video_path in valid_videos:
            dur = get_audio_duration(ffmpeg_path, video_path)
            if dur > 0:
                total_duration += dur
    
    print(f"[COMPILE] Concatenation list: {len(concat_list)} video segments")
    print(f"[COMPILE] Estimated total duration: {total_duration:.1f}s")
    
    # Create temporary concat demux file for FFmpeg
    concat_file = os.path.join(OUTPUT_DIR, "concat_list.txt")
    try:
        with open(concat_file, 'w') as f:
            for video_path in concat_list:
                # Escape backslashes for Windows paths
                escaped_path = video_path.replace("\\", "/")
                f.write(f"file '{escaped_path}'\n")
        print(f"[COMPILE] Created concat file: {concat_file}")
    except Exception as e:
        print(f"[ERROR] Failed to create concat file: {e}")
        return False
    
    # Select background music
    music_path = None
    if music_folder is None:
        music_folder = MUSIC_DIR
    
    if music_folder and os.path.isdir(music_folder):
        music_files = list(Path(music_folder).glob("*.mp3")) + list(Path(music_folder).glob("*.wav")) + list(Path(music_folder).glob("*.m4a"))
        if music_files:
            music_path = str(random.choice(music_files))
            print(f"[COMPILE] Selected background music: {os.path.basename(music_path)}")
        else:
            print("[WARNING] No music files found in music folder")
    else:
        print(f"[WARNING] Music folder not found: {music_folder}")
    
    # Build FFmpeg command to concatenate videos and add music
    ensure_output_dir(output_path)
    
    if music_path and os.path.exists(music_path):
        # Concatenate videos + add music overlay
        cmd = [
            ffmpeg_path, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-i", music_path,
            "-filter_complex",
            f"[0:v]scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}[v];[0:a]volume=1.0[a0];[1:a]volume={music_volume},aloop=loop=-1:size=2e+9[a1];[a0][a1]amix=inputs=2:duration=longest:dropout_transition=0[aout]",
            "-map", "[v]",
            "-map", "[aout]",
            "-c:v", "libx264",
            "-c:a", "aac",
            "-b:a", AUDIO_BITRATE,
            "-r", str(VIDEO_FPS),
            "-pix_fmt", "yuv420p",
            "-t", f"{target_seconds:.1f}",
            output_path
        ]
        print("[COMPILE] Adding background music to compilation")
    else:
        # Just concatenate videos without music
        cmd = [
            ffmpeg_path, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c:v", "libx264",
            "-c:a", "aac",
            "-b:a", AUDIO_BITRATE,
            "-r", str(VIDEO_FPS),
            "-pix_fmt", "yuv420p",
            "-t", f"{target_seconds:.1f}",
            output_path
        ]
        print("[COMPILE] Creating compilation without additional music")
    
    # Execute FFmpeg command
    try:
        print("[COMPILE] Starting compilation... this may take a few minutes")
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            final_duration = get_audio_duration(ffmpeg_path, output_path)
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"[OK] Compilation created successfully!")
            print(f"    Output: {output_path}")
            print(f"    Duration: {final_duration:.1f}s ({final_duration/60:.1f} min)")
            print(f"    Size: {size_mb:.1f} MB")
            
            # Cleanup temp concat file
            try:
                os.remove(concat_file)
            except:
                pass
            
            return True
        else:
            print("[ERROR] Output file not created or is empty")
            return False
            
    except subprocess.TimeoutExpired:
        print("[ERROR] Compilation timed out (video too large or system slow)")
        return False
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] FFmpeg error: {e.stderr}")
        return False
    except Exception as e:
        print(f"[ERROR] Compilation failed: {e}")
        return False


def batch_compile_videos(
    video_folder: str,
    output_folder: str,
    target_duration_minutes: int = 7,
    music_volume: float = 0.6
) -> List[str]:
    """
    Create multiple compilation videos from all videos in a folder.
    Groups videos into compilations of target duration.
    
    Args:
        video_folder: Folder containing video files to compile
        output_folder: Where to save compilation videos
        target_duration_minutes: Duration for each compilation (5-10 recommended)
        music_volume: Volume level for background music
    
    Returns:
        List of created compilation video paths
    """
    
    ensure_output_dir(output_folder)
    
    # Collect all video files
    video_files = []
    for ext in ['.mp4', '.mkv', '.mov', '.avi']:
        video_files.extend(list(Path(video_folder).glob(f"*{ext}")))
        video_files.extend(list(Path(video_folder).glob(f"*{ext.upper()}")))
    
    if not video_files:
        print(f"[ERROR] No video files found in {video_folder}")
        return []
    
    print(f"[COMPILE] Found {len(video_files)} video file(s) to compile")
    
    # Create compilations
    compilation_count = 0
    max_videos_per_compilation = 15  # Limit videos per compilation to avoid huge files
    created_compilations = []
    
    for i in range(0, len(video_files), max_videos_per_compilation):
        batch = [str(v) for v in video_files[i:i+max_videos_per_compilation]]
        compilation_count += 1
        output_path = os.path.join(output_folder, f"compilation_{compilation_count}_{target_duration_minutes}min.mp4")
        
        print(f"\n[COMPILE] Creating compilation {compilation_count} from {len(batch)} video(s)")
        if create_compilation_video(
            batch,
            output_path,
            target_duration_minutes,
            music_volume=music_volume
        ):
            created_compilations.append(output_path)
    
    return created_compilations


def ensure_output_dir(file_path: str) -> bool:
    """Ensure the directory for a file path exists."""
    directory = os.path.dirname(file_path)
    if directory:
        os.makedirs(directory, exist_ok=True)
        return True
    return True


# Example usage (for analysis purposes)
if __name__ == "__main__":
    print("\n" + "="*70)
    print("VIDEO COMPILATION UTILITY - For Analysis Only")
    print("="*70)
    
    # Find some existing videos to compile
    video_folder = str(Path(OUTPUT_DIR) / "videos")
    if os.path.isdir(video_folder):
        print(f"\nScanning for videos in: {video_folder}")
        
        videos = list(Path(video_folder).glob("*.mp4"))
        if videos:
            print(f"Found {len(videos)} video(s)")
            
            # Create a 7-minute compilation
            output_file = str(Path(OUTPUT_DIR) / "compilation_7min.mp4")
            print(f"\nCreating 7-minute compilation...")
            print(f"Output: {output_file}")
            
            success = create_compilation_video(
                [str(v) for v in videos[:10]],  # Use first 10 videos
                output_file,
                target_duration_minutes=7,
                music_volume=0.5
            )
            
            if success:
                print("\n✅ Compilation created successfully!")
                print(f"You can now analyze it for quality, pacing, and music levels.")
            else:
                print("\n❌ Compilation creation failed")
        else:
            print("No videos found. Generate some videos first using: python main.py")
    else:
        print(f"Videos folder not found: {video_folder}")
        print("Generate some videos first using: python main.py --mode single")
