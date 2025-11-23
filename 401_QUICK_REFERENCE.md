# Quick Reference: 401 Error Fix

## TL;DR (Too Long; Didn't Read)

```bash
# 1. Get a free Pixabay key (2 minutes)
# Visit: https://pixabay.com/api/ → Enter email → Copy key

# 2. Update config.py (1 minute)
# Replace line 54: PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "YOUR_KEY_HERE")

# 3. Test (1 minute)
python test_api_keys.py

# 4. Generate video (5 minutes)
python main.py --mode single

# Done! ✅
```

---

## Decision Tree

```
You got "401 Unauthorized" error
    ↓
Choice: How much time do you have?
    
    ├─ 5 minutes → Run: python fix_api_401.py
    │             (Interactive setup wizard)
    │
    ├─ 10 minutes → Manual steps below ↓
    │
    └─ Just want to understand → Read: 401_ERROR_SOLUTION.md
```

---

## Manual Steps (10 Minutes)

### Step 1: Get API Key (2 minutes)
1. Open browser: https://pixabay.com/api/
2. Enter your email
3. Accept terms
4. **Copy** the API key shown

### Step 2: Update Config (1 minute)
Open `config.py` and find line ~54:
```python
# OLD (broken):
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "53048266-e6c78d1af72d644af2df5823c")

# NEW (your key):
PIXABAY_KEY = os.environ.get("PIXABAY_KEY", "PASTE_YOUR_KEY_HERE")
```

### Step 3: Test (1 minute)
```bash
python test_api_keys.py
```

Expected output:
```
✅ Pixabay API key is VALID
   Found 50000+ matching photos
```

### Step 4: Generate Video (5 minutes)
```bash
python main.py --mode single
```

Expected output:
```
[SEARCH] Searching Pixabay...
[OK] Downloaded Pixabay image
[TTS] Generating voice...
[AUDIO] Mixing audio...
[VIDEO] Creating video...
✅ Video complete!
```

---

## Tools Available

### For Quick Diagnosis
```bash
python test_api_keys.py
```
Shows which API works/fails in 30 seconds.

### For Automated Setup
```bash
python fix_api_401.py
```
Interactive wizard - just follow prompts (5 minutes).

### For Manual Setup
1. Get key from https://pixabay.com/api/
2. Edit config.py line 54
3. Done!

---

## Error Reference

### 401 Unauthorized
**Cause**: Invalid/expired API key  
**Fix**: Get new key from API provider

### 429 Too Many Requests
**Cause**: Rate limit exceeded  
**Fix**: Auto-retries in 60 seconds (you don't need to do anything)

### 400 Bad Request
**Cause**: Malformed request or invalid key format  
**Fix**: Get new key from API provider

### Timeout
**Cause**: API server slow or network issue  
**Fix**: Retries automatically, usually succeeds on retry

### Connection Error
**Cause**: No internet or API server down  
**Fix**: Check internet, try again in a minute

---

## API Providers

### Pixabay (Recommended ⭐)
- **Website**: https://pixabay.com/api/
- **Free Tier**: ✅ Yes, unlimited
- **Signup**: Quick (email only)
- **Key Length**: 30-40 characters
- **Status**: Excellent reliability

### Pexels (Optional)
- **Website**: https://www.pexels.com/api/new/
- **Free Tier**: ✅ Yes, 200/hour
- **Signup**: Quick (email only)
- **Key Length**: 40+ characters
- **Status**: Good reliability

---

## Files to Know

| File | Purpose | When to Use |
|------|---------|------------|
| `test_api_keys.py` | Check which API works | When debugging |
| `fix_api_401.py` | Auto-setup wizard | When lazy (recommended) |
| `401_ERROR_SOLUTION.md` | Quick fix guide | Quick reference |
| `API_KEY_SETUP.md` | Detailed guide | Need all details |
| `config.py` | Configuration | Manual setup |

---

## Security Tips

❌ **DON'T**: Commit API keys to git
```bash
# Bad:
git add config.py  # Contains real API key
git push
```

✅ **DO**: Use environment variables
```bash
# Good:
set PIXABAY_KEY=your_key_here
python main.py
```

✅ **DO**: Use .env file
```bash
# Create .env file with:
PIXABAY_KEY=your_key_here

# Add to .gitignore
echo .env >> .gitignore

# Load in Python:
from dotenv import load_dotenv
load_dotenv()
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Still getting 401" | Run `test_api_keys.py` to verify key |
| "Key not found" | Make sure you saved config.py changes |
| "Different error now" | Progress! Try the next API in fallback chain |
| "No internet" | Check connection, try again in 1 min |
| "API server down" | Wait 5 minutes, try again |
| "Rate limited" | Wait 1 hour, system auto-retries |
| "Lost my key" | Generate new one from API website |

---

## Success Indicators

✅ Video generates with real image background  
✅ No 401 errors in console output  
✅ `test_api_keys.py` shows "✅ WORKING"  
✅ `output/final_video.mp4` created  
✅ Video has Pixabay image, not gradient fallback  

---

## Still Having Issues?

1. **First**: Run `python test_api_keys.py`
   - Shows exactly which API is failing
   
2. **Then**: Read error message carefully
   - It tells you which API to fix
   
3. **Next**: Follow link in error message
   - Takes you to get new key
   
4. **Finally**: Update config.py
   - Paste your new key

5. **Still stuck?** See:
   - `401_ERROR_SOLUTION.md` - Multiple approaches
   - `API_KEY_SETUP.md` - Detailed steps
   - `PEXELS_401_FIX.md` - Technical explanation

---

**Current Status**: Your Pexels key is invalid  
**Solution**: Use Pixabay instead (takes 10 mins max)  
**Difficulty**: ⭐ Very Easy  
**Time to Fix**: 5-10 minutes  

**Recommended**: Run `python fix_api_401.py` for hands-free setup! 🚀
