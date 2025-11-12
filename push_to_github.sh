#!/bin/bash
# Git Push Script - Run this to push to GitHub
# Replace YOUR_USERNAME with your actual GitHub username

echo "==============================================="
echo "Motivational Video Generator - GitHub Push"
echo "==============================================="
echo ""
echo "Before running this script:"
echo "1. Create repository at: github.com/new"
echo "   Name it: motivational-video-generator"
echo ""
echo "2. Get your Personal Access Token:"
echo "   Go to: github.com/settings/tokens"
echo "   Generate new token, select 'repo' scope"
echo ""
echo "==============================================="
echo ""

# Set your GitHub username (CHANGE THIS!)
USERNAME="YOUR_USERNAME"

if [ "$USERNAME" = "YOUR_USERNAME" ]; then
    echo "ERROR: Please change YOUR_USERNAME in this script!"
    echo "Edit this file and replace YOUR_USERNAME with your actual GitHub username"
    exit 1
fi

echo "Pushing as user: $USERNAME"
echo ""

# Add remote
echo "[1/4] Adding GitHub remote..."
git remote add origin https://github.com/$USERNAME/motivational-video-generator.git 2>/dev/null || git remote set-url origin https://github.com/$USERNAME/motivational-video-generator.git

# Ensure main branch
echo "[2/4] Ensuring main branch..."
git branch -M main

# Show what will be pushed
echo "[3/4] Ready to push:"
git log --oneline -3

echo ""
echo "[4/4] Pushing to GitHub..."
echo "When prompted: paste your Personal Access Token (not password)"
echo ""

git push -u origin main

echo ""
echo "==============================================="
echo "✅ Push complete!"
echo "Your repository: https://github.com/$USERNAME/motivational-video-generator"
echo "==============================================="
