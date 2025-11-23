# API Key Setup Guide

## Problem: 401 Unauthorized Errors

If you're seeing errors like:
```
Request failed (2/5): 401 Client Error: Unauthorized for url: https://api.pexels.com/v1/search
```

This means your API key is invalid, expired, or not set correctly.

## Solution: Get Valid API Keys

### Option 1: Use Pixabay (Recommended - FREE & Reliable)

**Pixabay** is very reliable and has generous free tier:
- ✅ Free forever
- ✅ No credit card required
- ✅ High-quality images
- ✅ 100+ requests/hour free

**Steps**:
1. Go to: https://pixabay.com/api/
2. Create a free account (or use existing)
3. Copy your API key
4. Update `config.py`:
   ```python
   PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_KEY_HERE")
   ```
5. Or set environment variable:
   ```bash
   # Windows Command Prompt
   set PIXABAY_KEY=your_key_here
   
   # Windows PowerShell
   $env:PIXABAY_KEY="your_key_here"
   
   # Linux/Mac
   export PIXABAY_KEY="your_key_here"
   ```

### Option 2: Use Pexels (FREE but Requires Key)

**Pexels** is also free and high-quality:
- ✅ Free with API key
- ✅ Beautiful nature images
- ✅ 200 requests/hour free tier
- ✅ Limited to 40 requests/hour without auth

**Steps**:
1. Go to: https://www.pexels.com/api/new/
2. Enter your email and accept terms
3. You'll get an instant API key
4. Update `config.py`:
   ```python
   PEXELS_KEY = os.environ.get("PEXELS_KEY", "YOUR_KEY_HERE")
   ```
5. Or set environment variable:
   ```bash
   set PEXELS_KEY=your_key_here
   ```

## Verify API Keys Are Working

### Quick Test Script

Create `test_api_keys.py`:

```python
#!/usr/bin/env python3
import requests
from config import PEXELS_KEY, PIXABAY_KEY

def test_pexels():
    if not PEXELS_KEY:
        print("❌ PEXELS_KEY not set")
        return False
    
    print(f"Testing Pexels with key: {PEXELS_KEY[:10]}...")
    response = requests.get(
        "https://api.pexels.com/v1/search",
        headers={"Authorization": PEXELS_KEY},
        params={"query": "nature", "per_page": 1}
    )
    
    if response.status_code == 200:
        print("✅ Pexels API key is valid")
        return True
    else:
        print(f"❌ Pexels API error: {response.status_code}")
        if response.status_code == 401:
            print("   Authentication failed - key is invalid or expired")
        return False

def test_pixabay():
    if not PIXABAY_KEY:
        print("❌ PIXABAY_KEY not set")
        return False
    
    print(f"Testing Pixabay with key: {PIXABAY_KEY[:10]}...")
    response = requests.get(
        "https://pixabay.com/api/",
        params={"key": PIXABAY_KEY, "q": "nature", "per_page": 1}
    )
    
    if response.status_code == 200:
        print("✅ Pixabay API key is valid")
        return True
    else:
        print(f"❌ Pixabay API error: {response.status_code}")
        if response.status_code == 400:
            print("   Invalid API key")
        return False

if __name__ == "__main__":
    print("Testing API keys...\n")
    pexels_ok = test_pexels()
    print()
    pixabay_ok = test_pixabay()
    
    print("\n" + "="*50)
    if pexels_ok or pixabay_ok:
        print("✅ At least one API is working")
    else:
        print("❌ No working APIs - get keys from the links above")
```

Run it:
```bash
python test_api_keys.py
```

## Current Configuration

Your `config.py` currently has:

```python
# API Keys
PEXELS_KEY = os.environ.get("PEXELS_KEY", "YOUR_CURRENT_KEY_HERE")
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_CURRENT_KEY_HERE")
```

**Note**: The hardcoded fallback keys should be **YOUR OWN** keys, not test keys.

## Recommended Setup

1. **Create a `.env` file** in the project root:
   ```
   PEXELS_KEY=your_pexels_key
   PIXABAY_KEY=your_pixabay_key
   ```

2. **Load it in your code** with python-dotenv:
   ```bash
   pip install python-dotenv
   ```

3. **In config.py**:
   ```python
   from dotenv import load_dotenv
   load_dotenv()  # Load from .env file
   
   PEXELS_KEY = os.environ.get("PEXELS_KEY", "")
   PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "")
   ```

## Fallback Strategy

The system automatically tries in this order:
1. **Pexels** - If key is valid
2. **Pixabay** - If Pexels fails
3. **Fallback Image** - If both APIs fail (creates a solid gradient)

So even if one API fails, videos will still generate!

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| 401 Unauthorized | Invalid/expired key | Get new key from API provider |
| 400 Bad Request | Malformed request | Check key format (should be long string) |
| 429 Too Many Requests | Rate limit exceeded | System auto-waits and retries |
| Timeout | API server slow | Automatically retries |
| Empty/404 Not Found | Key doesn't exist | Generate new key from API website |

## Security Note

⚠️ **Never commit API keys to git!**

Instead:
- ✅ Use environment variables (set in your system or .env file)
- ✅ Use `.gitignore` for sensitive files
- ✅ Keep keys in `.env` (add to .gitignore)
- ❌ Don't hardcode real keys in version control

## Next Steps

1. Get a **free Pixabay key**: https://pixabay.com/api/
2. Update `PIXABAY_KEY` in `config.py`
3. Run a test video generation: `python main.py --mode single`
4. System will use Pixabay (or Pexels if you add that too)

For production, use Pixabay as primary (more reliable) and Pexels as backup.
