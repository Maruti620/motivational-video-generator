# AI Assistant Instructions for Motivational Video Generator

## Project Overview
This is a Python-based automated system that generates and uploads motivational YouTube Shorts. The system:
1. Fetches motivational quotes from APIs or fallbacks
2. Creates visually appealing images with overlaid quotes
3. Generates text-to-speech audio and adds background music
4. Combines everything into vertical format videos (1080x1920)
5. Handles YouTube upload with SEO-optimized metadata

## Key Components

### Media Generation Pipeline (`media/`)
- `images.py`: Handles background image acquisition (Pexels/Pixabay APIs) and quote overlay
- `audio.py`: Manages TTS generation and background music selection
- `video.py`: Combines image + audio using FFmpeg

### Content & Metadata (`quotes/`, `seo/`)
- `quote_sources.py`: Multi-source quote fetching with fallbacks (API Ninjas, FavQs)
- `metadata.py`: AI-powered SEO optimization using OpenRouter API

### YouTube Integration (`youtube/`)
- `uploader.py`: Handles OAuth2 authentication and video upload
- Uses token-based authentication with refresh capabilities

## Critical Dependencies
1. FFmpeg: Required for video processing, path configurable in `config.py`
2. API Keys: Multiple providers supported with environment variable fallbacks
3. Python Packages: See `requirements.txt` for core dependencies
4. Background Music: Local folder configured via `MUSIC_DIR` in `config.py`

## Developer Workflows

### Setup & Testing
```bash
pip install -r requirements.txt
python -m seo.metadata  # Test SEO generation
```

### Configuration
1. All settings in `config.py`:
   - API keys (with env var fallbacks)
   - Path configurations (FFmpeg, music, etc.)
   - Video dimensions & branding
   - OAuth2 credentials for YouTube

### Common Patterns
1. Robust API handling:
   - Multiple fallback sources for quotes
   - Exponential backoff retry logic
   - Local fallbacks when APIs fail

2. File Management:
   - Use `OUTPUT_DIR` for temporary and final files
   - Safe file operations with `.tmp` files
   - Automated cleanup after processing

3. Error Handling:
   - Extensive try/except blocks with meaningful messages
   - Status emoji in console output (✅, ❗, ⚠️, etc.)
   - Maximum retry attempts configured in `config.py`

## Integration Points
1. Image Sources:
   - Primary: Pexels API
   - Secondary: Pixabay API
   - Fallback: Generated solid background

2. Audio Pipeline:
   - TTS: Google Text-to-Speech (gTTS)
   - Music: Local folder with supported formats (.mp3, .wav, .m4a)

3. SEO Generation:
   - Primary: OpenRouter API (multiple AI models)
   - Fallback: Template-based generation with location awareness

## Project-Specific Conventions
1. Configuration precedence:
   - Environment variables
   - Config file values
   - Hardcoded defaults

2. Resource management:
   - Temporary files in `OUTPUT_DIR`
   - Automatic cleanup after processing
   - Safe file operations with atomic moves

3. Output formatting:
   - Emoji status indicators
   - Progress updates for long operations
   - JSON for structured metadata