import os
import subprocess
from typing import Optional
from config import OUTPUT_DIR, VIDEO_WIDTH, VIDEO_HEIGHT
from utils.helpers import find_ffmpeg

def mix_audio_and_make_video(image_path: str, voice_path: str, music_path: Optional[str], output_video_path: str) -> bool:
    """Combines image + voice + optional music into final MP4 using ffmpeg."""
    ffmpeg_path = find_ffmpeg()
    if not ffmpeg_path:
        print("❗ ffmpeg not found. Set DEFAULT_FFMPEG_PATH or add to PATH.")
        return False

    tmp_dir = os.path.join(OUTPUT_DIR, "tmp_audio")
    os.makedirs(tmp_dir, exist_ok=True)
    voice_wav = os.path.join(tmp_dir, "voice.wav")
    music_wav = os.path.join(tmp_dir, "music.wav")
    mixed_audio = os.path.join(tmp_dir, "mixed.aac")

    try:
        subprocess.run([
            ffmpeg_path, "-y", "-i", voice_path,
            "-ac", "2", "-ar", "48000", "-vn", "-f", "wav", voice_wav
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        if music_path:
            subprocess.run([
                ffmpeg_path, "-y", "-i", music_path,
                "-ac", "2", "-ar", "48000", "-vn", "-f", "wav", music_wav
            ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            mix_duration = probe_duration(ffmpeg_path, voice_wav)
            filter_complex = (
                f"[0:a]volume=1.0[a0];"
                f"[1:a]volume=0.35[a1];"
                f"[a0][a1]amix=inputs=2:duration=shortest:dropout_transition=0[aout]"
            )
            subprocess.run([
                ffmpeg_path, "-y",
                "-i", voice_wav, "-i", music_wav,
                "-filter_complex", filter_complex,
                "-map", "[aout]", "-t", f"{mix_duration:.3f}",
                "-c:a", "aac", "-b:a", "192k", mixed_audio
            ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            print("🎧 Mixed voice + music.")
        else:
            subprocess.run([
                ffmpeg_path, "-y", "-i", voice_wav,
                "-c:a", "aac", "-b:a", "192k", mixed_audio
            ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            print("ℹ️ No music provided; using voice-only audio.")

        subprocess.run([
            ffmpeg_path, "-y",
            "-loop", "1", "-i", os.path.abspath(image_path),
            "-i", os.path.abspath(mixed_audio),
            "-c:v", "libx264", "-tune", "stillimage",
            "-vf", f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}",
            "-r", "30", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", os.path.abspath(output_video_path)
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"✅ Video created: {output_video_path}")
        return True

    except subprocess.CalledProcessError as e:
        print("❗ ffmpeg failed:", e.stderr or str(e))
        return False
    finally:
        cleanup_tmp(tmp_dir)

def probe_duration(ffmpeg_path: str, path: str) -> float:
    """Extracts duration from media file using ffmpeg."""
    p = subprocess.run([ffmpeg_path, "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for line in p.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            hh, mm, ss = part.split(":")
            return int(hh) * 3600 + int(mm) * 60 + float(ss)
    return 0.0

def cleanup_tmp(tmp_dir: str):
    """Deletes temporary audio files."""
    try:
        for f in os.listdir(tmp_dir):
            os.remove(os.path.join(tmp_dir, f))
        os.rmdir(tmp_dir)
    except Exception:
        pass
