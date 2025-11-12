# QUICK GIT COMMANDS - Copy & Paste Ready

## Replace YOUR_USERNAME with your actual GitHub username!

### Quick Setup (HTTPS Method - Easiest)

```bash
git remote add origin https://github.com/YOUR_USERNAME/motivational-video-generator.git
git branch -M main
git push -u origin main
```

### Quick Setup (SSH Method - More Secure)

```bash
git remote add origin git@github.com:YOUR_USERNAME/motivational-video-generator.git
git branch -M main
git push -u origin main
```

---

## Step-by-Step:

### 1. Create Repository on GitHub
- Go to github.com → Click + icon → "New repository"
- Name: `motivational-video-generator`
- DO NOT initialize with README/gitignore
- Click "Create repository"

### 2. Add Remote & Push (Windows PowerShell or Bash)

**For HTTPS (easier):**
```powershell
cd C:\n8n-shorts\motivational_video_generator
git remote add origin https://github.com/YOUR_USERNAME/motivational-video-generator.git
git branch -M main
git push -u origin main
```

**For SSH (more secure):**
```powershell
cd C:\n8n-shorts\motivational_video_generator
git remote add origin git@github.com:YOUR_USERNAME/motivational-video-generator.git
git branch -M main
git push -u origin main
```

### 3. When Prompted for HTTPS:
- Username: Your GitHub username
- Password: Your GitHub Personal Access Token (NOT your password)

**To create a token:**
1. github.com → Settings → Developer settings → Personal access tokens
2. Generate new token → Select "repo" scope
3. Copy and paste as password

---

## After First Push - Common Workflows

### Update and push new changes:
```bash
git add .
git commit -m "your message here"
git push
```

### Check what's ready to push:
```bash
git status
```

### See your commits:
```bash
git log --oneline -10
```

### See the remote URL:
```bash
git remote -v
```

---

## Your Current Status

- ✅ Local repository initialized
- ✅ All changes committed (commit: da848f5)
- ⏳ Ready to push to GitHub

**Total files:** 242 files  
**Last commit message:** "feat: improve video generation with countdown timer, 30s duration..."

---

## Troubleshooting

**Error: "remote origin already exists"**
```bash
git remote remove origin
# Then run the add command again
```

**Error: "fatal: Authentication failed"**
- Use Personal Access Token, not your password
- Generate token at: github.com/settings/tokens

**Can't remember username?**
```bash
git config user.name
git config user.email
```

---

## Done! After Push:

Your code will be at: `https://github.com/YOUR_USERNAME/motivational-video-generator`

Share the link with others to:
- Show your project
- Get collaborators
- Deploy it
- Create issues/PRs
