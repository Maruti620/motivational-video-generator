# Git Setup Guide - Push to New Repository

## Step 1: Create a New Repository on GitHub

1. Go to [GitHub.com](https://github.com)
2. Click the **"+"** icon in the top right corner
3. Select **"New repository"**
4. Fill in the details:
   - **Repository name:** `motivational-video-generator` (or your preferred name)
   - **Description:** `Automated YouTube Shorts generator with AI-powered motivational content`
   - **Visibility:** Choose **Public** or **Private**
   - **DO NOT** initialize with README, .gitignore, or license (we already have code)
5. Click **"Create repository"**

---

## Step 2: Add Remote and Push (Choose ONE method below)

### **Method A: HTTPS (Easier for beginners)**

```bash
# Navigate to your project directory
cd c:\n8n-shorts\motivational_video_generator

# Add the remote repository
git remote add origin https://github.com/YOUR_USERNAME/motivational-video-generator.git

# Rename branch to main if needed
git branch -M main

# Push your code
git push -u origin main
```

**When prompted:** Enter your GitHub username and personal access token (not password)

To create a personal access token:
1. Go to GitHub Settings > Developer settings > Personal access tokens
2. Click "Generate new token"
3. Select scopes: `repo` (full control of private repositories)
4. Copy the token and use it as password

---

### **Method B: SSH (More secure, requires setup)**

```bash
# Navigate to your project directory
cd c:\n8n-shorts\motivational_video_generator

# Add the remote repository
git remote add origin git@github.com:YOUR_USERNAME/motivational-video-generator.git

# Rename branch to main if needed
git branch -M main

# Push your code
git push -u origin main
```

**First time SSH setup:**
```bash
# Generate SSH key (if you don't have one)
ssh-keygen -t ed25519 -C "your_email@example.com"

# Press Enter 3 times to use default settings
# Copy the public key
cat ~/.ssh/id_ed25519.pub

# Add it to GitHub: Settings > SSH and GPG keys > New SSH key
```

---

## Step 3: Verify Your Push

```bash
# Check current remote
git remote -v

# Check your commit history
git log --oneline -5

# Visit your GitHub repo URL to see the code
# https://github.com/YOUR_USERNAME/motivational-video-generator
```

---

## Step 4: Create a .gitignore (Optional but Recommended)

Create `.gitignore` file in your project root:

```bash
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
*.egg-info/
dist/
build/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Project specific
output/
logs/
*.mp4
*.mp3
*.jpg
*.png
youtube_token.json
.env

# OS
.DS_Store
Thumbs.db
```

Then commit it:
```bash
git add .gitignore
git commit -m "chore: add .gitignore"
git push
```

---

## Step 5: Set Up GitHub Actions (Optional)

Create `.github/workflows/test.yml` to run automated tests:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/
```

---

## Common Commands After Setup

```bash
# Check status
git status

# Add changes
git add .

# Commit changes
git commit -m "description of changes"

# Push to GitHub
git push

# Pull latest changes
git pull

# Create a new branch
git checkout -b feature-name

# Switch branch
git checkout main

# List branches
git branch -a
```

---

## Troubleshooting

**Error: "fatal: remote origin already exists"**
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/motivational-video-generator.git
```

**Error: "Repository not found"**
- Check your username and repo name are correct
- Verify repository exists on GitHub
- For SSH: make sure SSH key is added to GitHub

**Error: "Authentication failed"**
- HTTPS: Use personal access token, not password
- SSH: Check your SSH key is added to GitHub

**Want to change remote URL later:**
```bash
# See current URL
git remote -v

# Change URL
git remote set-url origin https://github.com/NEW_USERNAME/NEW_REPO.git
```

---

## After First Push

**Create a README.md in your repo:**

```markdown
# Motivational Video Generator

Automated YouTube Shorts generator that creates motivational videos with quotes, background music, and AI-generated voice-overs.

## Features

- Fetches motivational quotes from multiple sources
- Generates background images from Pexels/Pixabay APIs
- Creates TTS audio using Microsoft Edge TTS (neural voices)
- Mixes background music with voice tracks
- Outputs vertical format videos (1080x1920) for YouTube Shorts
- Uploads to YouTube with SEO-optimized metadata

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py --mode single          # Generate one video
python main.py --mode auto --interval 1  # Auto-generate every hour
```

## Configuration

Edit `config.py` to customize:
- API keys
- Video dimensions
- Audio volumes
- Output directory
- Font settings
```

---

## Your Commit Already Exists!

Your latest commit is:
```
da848f5 - feat: improve video generation with countdown timer, 30s duration, and better text formatting
```

Just run the push commands above!
