#!/usr/bin/env python3
"""
Quick analysis tool to create compilation videos from existing generated shorts.
Use this to analyze video quality, music levels, pacing, and overall production.
"""

import sys
from pathlib import Path
from utils.video_compilation import create_compilation_video, batch_compile_videos
from config import OUTPUT_DIR


def analyze_with_compilation():
    """Create compilations for analysis purposes."""
    
    print("\n" + "="*70)
    print("VIDEO COMPILATION ANALYSIS TOOL")
    print("="*70)
    
    video_folder = Path(OUTPUT_DIR) / "videos"
    compilation_folder = Path(OUTPUT_DIR) / "compilations"
    
    if not video_folder.exists():
        print(f"\n❌ No videos folder found: {video_folder}")
        print("   Generate some videos first: python main.py --mode single")
        return False
    
    # Find existing videos
    videos = list(video_folder.glob("*.mp4"))
    if not videos:
        print(f"\n❌ No video files found in: {video_folder}")
        print("   Generate some videos first: python main.py --mode single")
        return False
    
    print(f"\n✅ Found {len(videos)} video(s) to analyze")
    print(f"   Location: {video_folder}")
    
    # Create compilation folder
    compilation_folder.mkdir(parents=True, exist_ok=True)
    
    # Option 1: Create a single 7-minute compilation
    print("\n" + "-"*70)
    print("ANALYSIS 1: 7-Minute Compilation (Standard Length)")
    print("-"*70)
    
    output_7min = str(compilation_folder / "analysis_7min.mp4")
    print(f"\nCreating 7-minute compilation from {len(videos)} videos...")
    print(f"Output: {output_7min}")
    
    success_7 = create_compilation_video(
        [str(v) for v in videos],
        output_7min,
        target_duration_minutes=7,
        music_volume=0.55
    )
    
    if success_7:
        print("\n✅ 7-minute compilation created!")
        print("   Check for: Video quality, music balance, pacing, quote readability")
    
    # Option 2: Create a 10-minute compilation
    print("\n" + "-"*70)
    print("ANALYSIS 2: 10-Minute Compilation (Long Format)")
    print("-"*70)
    
    output_10min = str(compilation_folder / "analysis_10min.mp4")
    print(f"\nCreating 10-minute compilation from {len(videos)} videos...")
    print(f"Output: {output_10min}")
    
    success_10 = create_compilation_video(
        [str(v) for v in videos],
        output_10min,
        target_duration_minutes=10,
        music_volume=0.6
    )
    
    if success_10:
        print("\n✅ 10-minute compilation created!")
        print("   Check for: Engagement over longer format, music diversity, viewer retention")
    
    # Summary
    print("\n" + "="*70)
    print("ANALYSIS SUMMARY")
    print("="*70)
    
    if success_7:
        print(f"\n✅ 7-min:  {output_7min}")
    else:
        print(f"\n❌ 7-min:  Failed to create")
    
    if success_10:
        print(f"✅ 10-min: {output_10min}")
    else:
        print(f"❌ 10-min: Failed to create")
    
    print("\n" + "-"*70)
    print("NEXT STEPS:")
    print("-"*70)
    print("""
1. Watch the compilations and analyze:
   - Are quotes readable against the backgrounds?
   - Is the voice clear and engaging?
   - Is the music at a good volume level (not too loud/soft)?
   - Do the images transition smoothly?
   - Is 5 seconds per image enough for readability?

2. Adjust as needed:
   - Change music_volume in the script (0.3-0.8 recommended)
   - Adjust voice rate in media/audio.py
   - Change target_duration_minutes for different lengths

3. For production:
   - Run: python main.py --mode auto --interval 1 --max-videos 100
   - Videos will be generated and uploaded automatically
    """)
    
    return success_7 or success_10


if __name__ == "__main__":
    success = analyze_with_compilation()
    sys.exit(0 if success else 1)
