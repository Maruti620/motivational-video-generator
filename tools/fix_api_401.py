#!/usr/bin/env python3
"""
Interactive script to fix the Pexels 401 error.
This script helps you get and configure a valid API key.
"""

import sys
import os
import re
from pathlib import Path


def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def print_step(num, text):
    """Print a numbered step."""
    print(f"\n[STEP {num}] {text}")
    print("-" * 70)


def get_pixabay_key():
    """Guide user to get Pixabay key."""
    print_step(1, "GET FREE PIXABAY API KEY")
    
    print("""
Your browser will open automatically, OR:

1. Go to: https://pixabay.com/api/
2. Enter your email address
3. Accept terms
4. You'll get your API key instantly!
5. Copy the key (it's a long string of numbers/letters)
""")
    
    input("Press ENTER once you have your Pixabay key ready...")
    
    while True:
        key = input("\nEnter your Pixabay API key: ").strip()
        
        if not key:
            print("❌ Key cannot be empty")
            continue
        
        if len(key) < 30:
            print(f"❌ Key too short ({len(key)} chars, need 30+)")
            continue
        
        if not re.match(r'^[a-zA-Z0-9\-_]+$', key):
            print("❌ Key contains invalid characters")
            continue
        
        print(f"✅ Key looks valid ({len(key)} characters)")
        return key


def get_pexels_key():
    """Guide user to get Pexels key."""
    print_step(2, "GET FREE PEXELS API KEY (OPTIONAL)")
    
    print("""
1. Go to: https://www.pexels.com/api/new/
2. Enter your email address
3. Accept terms
4. You'll get your API key instantly!
5. Copy the key (it's a long string)

(You can skip this if Pixabay works)
""")
    
    skip = input("Do you want to configure Pexels too? (y/n): ").lower()
    
    if skip != 'y':
        return None
    
    while True:
        key = input("\nEnter your Pexels API key: ").strip()
        
        if not key:
            print("⚠️  Skipping Pexels configuration")
            return None
        
        if len(key) < 40:
            print(f"❌ Key too short ({len(key)} chars, need 40+)")
            continue
        
        if not re.match(r'^[a-zA-Z0-9]+$', key):
            print("❌ Key contains invalid characters")
            continue
        
        print(f"✅ Key looks valid ({len(key)} characters)")
        return key


def update_config(pixabay_key, pexels_key=None):
    """Update config.py with new API keys."""
    print_step(3, "UPDATE CONFIGURATION")
    
    config_path = Path(__file__).parent / "config.py"
    
    if not config_path.exists():
        print(f"❌ Cannot find config.py at {config_path}")
        return False
    
    # Read current config
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Update Pixabay key
    print(f"Updating PIXABAY_KEY...")
    old_pixabay = re.search(
        r'PIXABAY_KEY = os\.environ\.get\("PIXABAY_KEY", "[^"]*"\)',
        content
    )
    
    if old_pixabay:
        new_pixabay = f'PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "{pixabay_key}")'
        content = content.replace(old_pixabay.group(0), new_pixabay)
        print(f"✅ Updated PIXABAY_KEY")
    else:
        print(f"⚠️  Could not find PIXABAY_KEY in config.py")
        print(f"   Please manually update it with: {pixabay_key[:10]}...")
    
    # Update Pexels key if provided
    if pexels_key:
        print(f"Updating PEXELS_KEY...")
        old_pexels = re.search(
            r'PEXELS_KEY = os\.environ\.get\("PEXELS_KEY", "[^"]*"\)',
            content
        )
        
        if old_pexels:
            new_pexels = f'PEXELS_KEY = os.environ.get("PEXELS_KEY", "{pexels_key}")'
            content = content.replace(old_pexels.group(0), new_pexels)
            print(f"✅ Updated PEXELS_KEY")
        else:
            print(f"⚠️  Could not find PEXELS_KEY in config.py")
    
    # Write updated config
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"\n✅ config.py updated successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to update config.py: {e}")
        return False


def test_apis():
    """Test the configured APIs."""
    print_step(4, "TEST API KEYS")
    
    print("Running API tests...\n")
    
    try:
        os.system("python test_api_keys.py")
        return True
    except Exception as e:
        print(f"❌ Could not run test: {e}")
        return False


def main():
    """Main interactive flow."""
    print_header("PEXELS 401 ERROR FIX - INTERACTIVE SETUP")
    
    print("""
This script will help you fix the:
  "401 Client Error: Unauthorized"
  
The fix is simple:
  1. Get a FREE API key from Pixabay
  2. Update config.py with your key
  3. Test that it works
  4. Done! Videos will generate properly
  
Estimated time: 5-10 minutes
""")
    
    input("Press ENTER to begin...")
    
    try:
        # Get Pixabay key
        pixabay_key = get_pixabay_key()
        
        # Get Pexels key (optional)
        pexels_key = get_pexels_key()
        
        # Update config
        if not update_config(pixabay_key, pexels_key):
            print("\n⚠️  Could not auto-update config.py")
            print("Please manually update with your keys")
            return 1
        
        # Test
        print_step(4, "TESTING YOUR API KEYS")
        test_apis()
        
        print_header("SETUP COMPLETE! ✅")
        
        print("""
Your API keys are now configured!

Next steps:
  1. Run a test: python main.py --mode single
  2. Video should generate with real background images
  3. If you see gradient fallback, run "python test_api_keys.py" again

Questions? See:
  - API_KEY_SETUP.md - Full setup guide
  - PEXELS_401_FIX.md - Detailed error explanation
""")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
