# GitHub Setup Guide - Chatbot 2.0

This guide shows you how to push your Chatbot 2.0 project to your GitHub account at [https://github.com/ntwari-bruce](https://github.com/ntwari-bruce).

---

## Step 1: Create a Proper .gitignore File

First, you should create/update a `.gitignore` file in your project root to exclude sensitive files and build artifacts.

**Location**: `/Users/ntwaribruce/Documents/Chatbot 2.0/.gitignore`

**Recommended content**:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv
*.egg-info/
dist/
build/

# Environment variables
.env
.env.local
.env.*.local

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Jupyter Notebook
.ipynb_checkpoints
*.ipynb_checkpoints/

# Data files (large files - consider using Git LFS)
*.bin
*.pdf
*.csv
*.jsonl
data/
ingestion/data/
ingestion/notebooks/data/

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db

# Node modules (for frontend)
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Build outputs
*.pyc
*.pyo
*.pyd
```

**Note**: The `.gitignore` above excludes large data files (`.bin`, `.pdf`, etc.). If you need to track these, consider using [Git LFS](https://git-lfs.github.com/).

---

## Step 2: Initialize Git Repository

Open your terminal and navigate to your project directory:

```bash
cd "/Users/ntwaribruce/Documents/Chatbot 2.0"
```

Initialize git:
```bash
git init
```

---

## Step 3: Configure Git (if not already done globally)

Set your name and email (if not already configured globally):

```bash
git config user.name "Ntwari Bruce"
git config user.email "your-email@example.com"
```

Or set globally for all repositories:
```bash
git config --global user.name "Ntwari Bruce"
git config --global user.email "your-email@example.com"
```

---

## Step 4: Stage and Commit Your Files

Add all files to staging:
```bash
git add .
```

Check what will be committed:
```bash
git status
```

Create your first commit:
```bash
git commit -m "Initial commit: RAG Chatbot 2.0 project"
```

---

## Step 5: Create Repository on GitHub

1. **Go to GitHub**: Navigate to [https://github.com/new](https://github.com/new)
2. **Repository Settings**:
   - **Repository name**: `chatbot-2.0` (or any name you prefer)
   - **Description**: "RAG Chatbot system for answering student handbook questions"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (since you already have files)
3. **Click "Create repository"**

---

## Step 6: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

**Add the remote repository**:
```bash
git remote add origin https://github.com/ntwari-bruce/chatbot-2.0.git
```

**Verify the remote**:
```bash
git remote -v
```

You should see:
```
origin  https://github.com/ntwari-bruce/chatbot-2.0.git (fetch)
origin  https://github.com/ntwari-bruce/chatbot-2.0.git (push)
```

---

## Step 7: Push to GitHub

**Rename your default branch to `main`** (if needed):
```bash
git branch -M main
```

**Push your code**:
```bash
git push -u origin main
```

If you're prompted for credentials:
- **Username**: `ntwari-bruce`
- **Password**: Use a [Personal Access Token](https://github.com/settings/tokens) (not your GitHub password)

---

## Step 8: Verify on GitHub

Visit your repository:
```
https://github.com/ntwari-bruce/chatbot-2.0
```

You should see all your files there!

---

## Alternative: Using SSH (Recommended for Future)

If you prefer SSH authentication:

1. **Generate SSH key** (if you don't have one):
   ```bash
   ssh-keygen -t ed25519 -C "your-email@example.com"
   ```

2. **Add SSH key to GitHub**:
   - Copy your public key: `cat ~/.ssh/id_ed25519.pub`
   - Go to [GitHub SSH Settings](https://github.com/settings/keys)
   - Click "New SSH key" and paste your key

3. **Use SSH URL instead**:
   ```bash
   git remote set-url origin git@github.com:ntwari-bruce/chatbot-2.0.git
   ```

---

## Future Updates

After making changes to your code:

```bash
# Stage changes
git add .

# Commit with a descriptive message
git commit -m "Description of your changes"

# Push to GitHub
git push
```

---

## Important Notes

1. **Sensitive Data**: Make sure your `.env` file is in `.gitignore` and never commit API keys or secrets
2. **Large Files**: The `.bin` files (FAISS indexes) are large. Consider:
   - Using Git LFS for large files
   - Or excluding them and documenting how to generate them
3. **Repository Name**: Replace `chatbot-2.0` with your preferred repository name in all commands above

---

## Troubleshooting

### Authentication Issues
- Use Personal Access Token instead of password
- Or set up SSH keys for easier authentication

### Large File Warnings
- If you get warnings about large files, either:
  - Add them to `.gitignore` (recommended for data files)
  - Use Git LFS: `git lfs install` then `git lfs track "*.bin"`

### Branch Name Conflicts
- If `main` branch already exists on GitHub, use:
  ```bash
  git push -u origin main --force
  ```
  (Be careful with `--force` if others are working on the repo)

---

## Quick Reference Commands

```bash
# Initialize
git init
git add .
git commit -m "Initial commit"

# Connect to GitHub
git remote add origin https://github.com/ntwari-bruce/chatbot-2.0.git
git branch -M main
git push -u origin main

# Future updates
git add .
git commit -m "Your commit message"
git push
```

