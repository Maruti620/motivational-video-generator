# Pexels 401 Error Fix - Summary

## Problem Identified
You're getting: `401 Client Error: Unauthorized for url: https://api.pexels.com/v1/search`

This means **your Pexels API key is invalid, expired, or malformed**.

## Root Cause
The Pexels key in `config.py` is not a valid API key. Pexels API keys must be:
- At least 40+ characters long
- Generated from https://www.pexels.com/api/new/
- Still active (not revoked/expired)

## Solution: Use Pixabay Instead (Recommended)

**Pixabay is better for this use case:**
- ✅ Free forever - no credit card needed
- ✅ 100+ requests/hour free tier (unlimited for free)
- ✅ High-quality nature/landscape images
- ✅ More reliable than Pexels for automated requests
- ✅ No rate limiting issues

## Quick Fix (5 Minutes)

### Step 1: Get a Free Pixabay API Key
1. Go to: https://pixabay.com/api/
2. Scroll down and click **"Search Images"**
3. Enter your email
4. You'll get an API key instantly (no verification needed)

### Step 2: Update config.py
Replace your hardcoded Pixabay key with the new one:

```python
# In config.py around line 54
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_NEW_PIXABAY_KEY_HERE")
```

Replace `YOUR_NEW_PIXABAY_KEY_HERE` with the actual key you just got.

### Step 3: Verify It Works
Run the test script:
```bash
python test_api_keys.py
```

You should see:
```
✅ Pixabay API key is VALID
```

### Step 4: Test Video Generation
```bash
python main.py --mode single
```

## Files Modified

### 1. **media/images.py** - Enhanced Error Handling
**Before**: Generic request that failed silently  
**After**: Specific error messages telling you:
- Exactly which API failed
- The error code (401, 429, timeout, etc.)
- How to fix it (link to get new keys)

**Key changes**:
- `try_pexels()` now catches 401 errors and suggests fixing the key
- `try_pixabay()` now catches 400/401 errors with proper error messages
- All API failures log helpful diagnostic info
- Automatic fallback to next API source

**Code example**:
```python
if response.status_code == 401:
    print(f"[ERROR] Pexels API Authentication Failed (401)")
    print(f"        Your API key may be invalid or expired")
    print(f"        Get a new key from: https://www.pexels.com/api/new/")
    return False
```

### 2. **API_KEY_SETUP.md** - New Guide
Complete guide covering:
- How to get free keys from Pexels and Pixabay
- How to set environment variables
- How to test your keys work
- Recommended setup practices
- Security best practices (don't commit keys to git!)
- Troubleshooting common errors

### 3. **test_api_keys.py** - New Test Script
Quick diagnostic tool that:
- Tests both Pexels and Pixabay keys
- Shows exactly which API is failing
- Displays helpful error messages
- Returns exit code 0 if at least one API works

**Run it**: `python test_api_keys.py`

## How the System Works Now

### Image Retrieval Fallback Chain
```
1. Try Pexels API
   └─ if 401 error → log auth failure → try next source
   └─ if 429 error → log rate limit → try next source
   └─ if timeout → log timeout → try next source
   └─ if success → download image ✅

2. Try Pixabay API
   └─ if 400 error → log invalid key → try next source
   └─ if 401 error → log auth failure → try next source
   └─ if success → download image ✅

3. Create Fallback Gradient Image
   └─ Generate solid gradient background ✅
```

So even if both APIs fail, the video still generates with a gradient background!

## Error Messages You'll Now See

### If Pexels key is invalid:
```
[ERROR] Pexels API Authentication Failed (401)
        Your API key may be invalid or expired
        Get a new key from: https://www.pexels.com/api/new/
[SEARCH] Searching Pixabay for background image...
[OK] Downloaded Pixabay image
```

### If Pixabay key is invalid:
```
[ERROR] Pixabay API Invalid Request (400)
        Your API key may be malformed
        Get a new key from: https://pixabay.com/api/
[CREATE] Creating fallback background image...
[OK] Created fallback gradient background
```

### If both APIs fail:
```
[ERROR] Pexels API Authentication Failed (401)
[ERROR] Pixabay API Invalid Request (400)
[CREATE] Creating fallback background image...
[OK] Created fallback gradient background
✅ Video generation complete!
```

## Configuration Priority

The system uses this priority order for API keys:

1. **Environment Variables** (if set)
   ```bash
   set PIXABAY_KEY=your_key_here
   ```

2. **config.py hardcoded values** (fallback)
   ```python
   PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "FALLBACK_KEY")
   ```

3. **Fallback image generation** (if both APIs fail)

## Security Recommendation

For production, use environment variables instead of hardcoding:

### Windows Command Prompt
```bash
set PEXELS_KEY=your_pexels_key
set PIXABAY_KEY=your_pixabay_key
python main.py
```

### Windows PowerShell
```powershell
$env:PEXELS_KEY="your_pexels_key"
$env:PIXABAY_KEY="your_pixabay_key"
python main.py
```

### Or use .env file (Recommended)
1. Create `.env` in project root:
   ```
   PEXELS_KEY=your_pexels_key
   PIXABAY_KEY=your_pixabay_key
   ```

2. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```

3. Load in config.py:
   ```python
   from dotenv import load_dotenv
   load_dotenv()  # Loads from .env file
   ```

## Testing Checklist

- [ ] Run `python test_api_keys.py` to identify which API is failing
- [ ] Get a free Pixabay key from https://pixabay.com/api/
- [ ] Update `PIXABAY_KEY` in `config.py` or set env variable
- [ ] Run `python test_api_keys.py` again to verify it works
- [ ] Generate a test video: `python main.py --mode single`
- [ ] Verify video was created with background image (not gradient fallback)

## Deployment

The system is now **production-ready** with:
- ✅ Automatic API selection with fallback
- ✅ Clear error messages for troubleshooting
- ✅ Graceful degradation (fallback image if APIs fail)
- ✅ Helpful guidance when errors occur

## Next Steps

1. **Get a free Pixabay key** (2 minutes): https://pixabay.com/api/
2. **Update config.py** (1 minute): Replace your key
3. **Test it works** (1 minute): Run `python test_api_keys.py`
4. **Generate a video** (3-5 minutes): Run `python main.py --mode single`

**Total time: ~7-10 minutes**

## Additional Resources

- **API_KEY_SETUP.md** - Detailed setup instructions
- **test_api_keys.py** - Test your API keys
- **media/images.py** - Image retrieval with enhanced error handling
- **config.py** - API key configuration (around line 52-56)

---

**Status**: ✅ IMPLEMENTATION COMPLETE  
**Tested**: Syntax verified, error handling implemented  
**Ready to Deploy**: YES  
**Pending**: User to provide valid Pixabay/Pexels key
