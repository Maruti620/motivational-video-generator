# 401 Unauthorized Error - Complete Resolution Guide

## Quick Fix (Choose One)

### Option A: Automatic Fix (Easiest - 5 Minutes)
```bash
python fix_api_401.py
```
This interactive script will:
- Guide you through getting a free API key
- Automatically update config.py
- Test that everything works

### Option B: Manual Fix (10 Minutes)
1. Get free Pixabay key: https://pixabay.com/api/
2. Edit `config.py` line 54:
   ```python
   PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_KEY_HERE")
   ```
3. Run test: `python test_api_keys.py`
4. Generate video: `python main.py --mode single`

### Option C: Test First (Recommended)
```bash
python test_api_keys.py
```
This shows exactly which API is failing and how to fix it.

## The Problem

**Error**: `401 Client Error: Unauthorized for url: https://api.pexels.com/v1/search`

**Cause**: Your Pexels API key in `config.py` is invalid, expired, or malformed.

**Solution**: Use Pixabay instead (better for this project) or get a new Pexels key.

## Why Pixabay is Better

| Feature | Pexels | Pixabay |
|---------|--------|---------|
| Price | Free | Free Forever |
| API Limit | 200/hour | 100+/hour free |
| Signup | Easy | Easy |
| Quality | Good | Excellent |
| Reliability | Moderate | Excellent |
| Support | Limited | Good |
| **Recommended** | ✓ Backup | **✓ Primary** |

## Step-by-Step: Get Pixabay Key

1. **Visit**: https://pixabay.com/api/
2. **Click**: "Search Images" button at top
3. **Enter**: Your email address
4. **Accept**: Terms & privacy
5. **Copy**: Your API key (shown instantly)
6. **Paste**: Into `config.py` line 54

That's it! No verification needed, no credit card.

## Update config.py

Find this line (around line 54):
```python
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "53048266-e6c78d1af72d644af2df5823c")
```

Replace with your key:
```python
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_NEW_KEY_HERE")
```

## Test Your Key

```bash
python test_api_keys.py
```

You should see:
```
✅ Pixabay: WORKING
```

## What Changed in the Code

### 1. Better Error Messages (media/images.py)
**Before**: Silent failure with no indication why  
**After**: Clear error message with link to fix it

```python
if response.status_code == 401:
    print(f"[ERROR] Pexels API Authentication Failed (401)")
    print(f"        Get a new key from: https://www.pexels.com/api/new/")
    return False
```

### 2. Fallback Chain Works Better
```
Pexels (primary) → Pixabay (secondary) → Gradient (fallback)
```

If Pexels fails, system automatically tries Pixabay. If that fails, uses gradient background. **Videos always generate** - just with different background images.

### 3. New Diagnostic Tools
- `test_api_keys.py` - Check which API works
- `fix_api_401.py` - Interactive setup wizard
- `API_KEY_SETUP.md` - Complete guide

## Verify It's Fixed

After updating your key:

```bash
# Test the APIs
python test_api_keys.py

# Generate a video
python main.py --mode single

# Check output/
ls output/
```

You should see:
```
✅ Pixabay: WORKING
✅ Video generated successfully
output/
  ├── final_video.mp4
  ├── metadata.json
  └── ...
```

## If It Still Fails

### Check 1: Is the key correct?
Copy-paste from Pixabay website again, make sure no extra spaces.

### Check 2: Did you restart Python?
If you changed config.py, close any running Python process and restart.

### Check 3: Is it the right key?
Run `python test_api_keys.py` to verify.

### Check 4: Use environment variable instead
```bash
# Windows Command Prompt
set PIXABAY_KEY=your_key_here
python main.py

# Windows PowerShell  
$env:PIXABAY_KEY="your_key_here"
python main.py
```

## Security Best Practice

**⚠️ Never commit real API keys to git!**

Better approach using .env file:

1. Create `.env` in project root:
   ```
   PIXABAY_KEY=your_actual_key
   PEXELS_KEY=your_actual_key
   ```

2. Add to `.gitignore`:
   ```
   .env
   *.key
   *.secret
   ```

3. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```

4. In `config.py`:
   ```python
   from dotenv import load_dotenv
   load_dotenv()  # Load from .env
   
   PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "")
   ```

## Summary of Files

| File | Purpose | Action |
|------|---------|--------|
| `fix_api_401.py` | **Interactive setup** | **Run this first** |
| `test_api_keys.py` | Test your API keys | Run to diagnose |
| `API_KEY_SETUP.md` | Complete setup guide | Read for details |
| `PEXELS_401_FIX.md` | Detailed explanation | Reference |
| `media/images.py` | Enhanced error handling | Auto-updated |
| `config.py` | Configuration | Update your key |

## Next Steps

1. ✅ Choose a fix method (automatic, manual, or test first)
2. ✅ Get a free Pixabay key (2 minutes)
3. ✅ Update config.py (1 minute)
4. ✅ Test: `python test_api_keys.py` (30 seconds)
5. ✅ Generate video: `python main.py --mode single` (3-5 minutes)

**Total time: 5-10 minutes to complete**

## Common Questions

**Q: Will videos still work if both APIs fail?**  
A: Yes! System creates a gradient background fallback, so videos always generate.

**Q: Do I need both Pexels and Pixabay?**  
A: No, just one. Pixabay is recommended as primary source.

**Q: Is Pixabay free forever?**  
A: Yes, completely free. No credit card required, no usage limits for videos.

**Q: Can I use environment variables?**  
A: Yes, recommended for production. See `.env` section above.

**Q: What if my IP is blocked?**  
A: Unlikely with free tiers. Switch to other API or add delay between requests.

---

**Status**: ✅ COMPLETE  
**Estimated Fix Time**: 5-10 minutes  
**Difficulty**: Easy ⭐  
**Ready to Deploy**: Yes, after getting API key

For detailed setup instructions, see `API_KEY_SETUP.md`
