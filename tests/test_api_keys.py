#!/usr/bin/env python3
"""
Test script to verify API keys are working correctly.
Run this before attempting video generation.
"""

import requests
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import PEXELS_KEY, PIXABAY_KEY


def test_pexels():
    """Test Pexels API key."""
    print("\n" + "="*60)
    print("PEXELS API TEST")
    print("="*60)
    
    if not PEXELS_KEY:
        print("❌ PEXELS_KEY not configured")
        return False
    
    if len(PEXELS_KEY) < 40:
        print(f"❌ PEXELS_KEY appears invalid (too short: {len(PEXELS_KEY)} chars)")
        print("   Get a valid key from: https://www.pexels.com/api/new/")
        return False
    
    print(f"Testing with key: {PEXELS_KEY[:20]}...{PEXELS_KEY[-10:]}")
    
    try:
        response = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": PEXELS_KEY},
            params={"query": "nature", "per_page": 1},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Pexels API key is VALID")
            print(f"   Found {data.get('total_results', 0)} matching photos")
            return True
        elif response.status_code == 401:
            print(f"❌ Pexels API Authentication Failed (401)")
            print(f"   Your API key is invalid or expired")
            print(f"   Get a new key from: https://www.pexels.com/api/new/")
            return False
        else:
            print(f"❌ Pexels API error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Pexels request timed out (API server slow?)")
        return False
    except Exception as e:
        print(f"❌ Pexels error: {str(e)}")
        return False


def test_pixabay():
    """Test Pixabay API key."""
    print("\n" + "="*60)
    print("PIXABAY API TEST")
    print("="*60)
    
    if not PIXABAY_KEY:
        print("❌ PIXABAY_KEY not configured")
        return False
    
    if len(PIXABAY_KEY) < 30:
        print(f"❌ PIXABAY_KEY appears invalid (too short: {len(PIXABAY_KEY)} chars)")
        print("   Get a valid key from: https://pixabay.com/api/")
        return False
    
    print(f"Testing with key: {PIXABAY_KEY[:20]}...{PIXABAY_KEY[-10:]}")
    
    try:
        response = requests.get(
            "https://pixabay.com/api/",
            params={
                "key": PIXABAY_KEY,
                "q": "nature",
                "per_page": 1,
                "orientation": "vertical"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Pixabay API key is VALID")
            print(f"   Found {data.get('totalHits', 0)} matching photos")
            return True
        elif response.status_code == 400:
            print(f"❌ Pixabay API Invalid Request (400)")
            print(f"   Your API key may be malformed")
            print(f"   Get a new key from: https://pixabay.com/api/")
            return False
        elif response.status_code == 401:
            print(f"❌ Pixabay API Authentication Failed (401)")
            print(f"   Your API key is invalid")
            return False
        else:
            print(f"❌ Pixabay API error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Pixabay request timed out (API server slow?)")
        return False
    except Exception as e:
        print(f"❌ Pixabay error: {str(e)}")
        return False


def main():
    """Run all API tests."""
    print("\n" + "="*60)
    print("API KEY VALIDATION TEST")
    print("="*60)
    
    pexels_ok = test_pexels()
    pixabay_ok = test_pixabay()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    if pexels_ok:
        print("✅ Pexels: WORKING")
    else:
        print("❌ Pexels: NOT WORKING")
    
    if pixabay_ok:
        print("✅ Pixabay: WORKING")
    else:
        print("❌ Pixabay: NOT WORKING")
    
    print("="*60)
    
    if pexels_ok or pixabay_ok:
        print("\n✅ At least one image API is working!")
        print("   Videos can be generated successfully.")
        return 0
    else:
        print("\n❌ No working image APIs detected!")
        print("\n   Quick fix:")
        print("   1. Get a FREE Pixabay key: https://pixabay.com/api/")
        print("   2. Update PIXABAY_KEY in config.py")
        print("   3. Run this test again")
        print("\n   OR")
        print("   1. Get a FREE Pexels key: https://www.pexels.com/api/new/")
        print("   2. Update PEXELS_KEY in config.py")
        print("   3. Run this test again")
        print("\n   See API_KEY_SETUP.md for detailed instructions.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
