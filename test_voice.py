#!/usr/bin/env python3
"""Quick test for the new voice settings."""
import asyncio
import sys
from pathlib import Path

async def test_voice():
    """Test edge-tts with GuyNeural voice and slower rate."""
    try:
        from edge_tts import Communicate
        
        text = "Success is not final, failure is not fatal. Please like and subscribe."
        output = Path("test_voice_output.mp3")
        
        print(f"[TEST] Generating TTS with PrabhatNeural voice at -70% rate (slower)...")
        communicate = Communicate(text=text, voice="en-IN-PrabhatNeural", rate="-70%")
        await communicate.save(str(output))
        
        if output.exists() and output.stat().st_size > 0:
            size_kb = output.stat().st_size / 1024
            print(f"✅ TTS generated successfully!")
            print(f"   File: {output}")
            print(f"   Size: {size_kb:.1f} KB")
            print(f"\n   Voice: en-US-GuyNeural (deep, bass-full male)")
            print(f"   Rate: -40% (40% slower than normal)")
            return True
        else:
            print("❌ Generated file is empty or missing")
            return False
            
    except Exception as e:
        print(f"❌ TTS Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_voice())
    sys.exit(0 if success else 1)
