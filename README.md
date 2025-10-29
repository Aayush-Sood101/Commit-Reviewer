# AI Commit Reviewer Agent 🤖

An intelligent AI-powered agent that automatically reviews commits in your GitHub repository using **Google's Gemini 2.5 Flash AI** and posts detailed, constructive code review comments directly on GitHub.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Gemini AI](https://img.shields.io/badge/AI-Gemini%202.5%20Flash-orange)
![GitHub API](https://img.shields.io/badge/GitHub-API-181717?logo=github)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🌟 Features

| Feature | Description |
|---------|-------------|
| 🧠 **AI-Powered Reviews** | Leverages Google's Gemini 2.5 Flash for intelligent code analysis |
| � **Comprehensive Analysis** | Evaluates code quality, security, performance, and best practices |
| 🔄 **Batch Processing** | Reviews multiple commits with configurable batch sizes (default: 20) |
| 📍 **Resume Support** | Start from any commit number to continue where you left off |
| 🗑️ **Smart Cleanup** | Automatically deletes old AI reviews before posting new ones |
| ⏭️ **Skip Existing** | Option to skip commits that already have AI reviews |
| 🎯 **Detailed Feedback** | Provides structured reviews with emojis for easy scanning |
| ⚡ **API Rate Limit Safe** | Built-in delays and batch limits to respect API quotas |

---

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Advanced Features](#advanced-features)
- [Review Structure](#review-structure)
- [Troubleshooting](#troubleshooting)
- [API Limits & Quotas](#api-limits--quotas)
- [Examples](#examples)
- [Contributing](#contributing)
- [License](#license)

---

## 🔧 Prerequisites

Before you begin, ensure you have:

1. **Python 3.8 or higher**
   ```bash
   python3 --version
   ```

2. **GitHub Personal Access Token**
   - Required scopes: `repo` (full control of private repositories)
   - [Generate token here](https://github.com/settings/tokens)

3. **Google Gemini API Key**
   - Free tier: 50 requests/day
   - [Get your API key](https://makersuite.google.com/app/apikey)

4. **Git Repository**
   - Your own GitHub repository with commits to review

---

## 📦 Installation

### 1. Clone or Navigate to the Project

```bash
cd /Users/aayushsood/Developer/AGENT
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# OR on Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Installed packages:**
- `google-generativeai` - Gemini AI SDK
- `PyGithub` - GitHub API wrapper
- `python-dotenv` - Environment variable management

---

## ⚙️ Configuration

### 1. Create Environment File

```bash
cp .env.example .env
```

### 2. Edit `.env` with Your Credentials

```env
# GitHub Configuration
GITHUB_TOKEN=ghp_your_personal_access_token_here
GITHUB_REPO=yourusername/repository-name

# Google Gemini Configuration
GEMINI_API_KEY=AIzaSy_your_gemini_api_key_here
```

### Getting Your Credentials

#### 🔑 GitHub Personal Access Token

1. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Click **"Generate new token (classic)"**
3. Give it a descriptive name: `AI Commit Reviewer`
4. Select scopes:
   - ✅ `repo` - Full control of private repositories
   - ✅ `public_repo` - Access public repositories
5. Click **"Generate token"**
6. **Copy the token immediately** (you won't see it again!)

#### 🤖 Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the API key

**Free Tier Limits:**
- 50 requests per day
- Rate limit: 2 requests per minute

---

## 🚀 Usage

### Basic Usage

Activate your virtual environment and run:

```bash
source venv/bin/activate
python commit_reviewer.py
```

### Default Behavior

- Reviews **20 commits** at a time
- Starts from the **first commit** (oldest)
- **Deletes old AI reviews** before posting new ones
- **Re-reviews** all commits (doesn't skip existing)

---

## 🎓 Advanced Features

### 1. Review Commits in Batches

To avoid API quota limits, review 20 commits at a time:

**First batch (commits 1-20):**
```python
# In commit_reviewer.py, set:
start_from=0
```

**Second batch (commits 21-40):**
```python
# In commit_reviewer.py, set:
start_from=20
```

**Third batch (commits 41-60):**
```python
# In commit_reviewer.py, set:
start_from=40
```

### 2. Customizing Review Parameters

Edit the `main()` function in `commit_reviewer.py`:

```python
agent.review_commits(
    days=None,                    # None = all commits, 7 = last week
    max_commits=20,               # Number of commits per batch
    skip_existing=False,          # True = skip already reviewed
    delete_old_comments=True,     # True = delete old AI reviews
    start_from=0                  # Start position (0 = first commit)
)
```

### 3. Review Only Recent Commits

Review commits from the last 7 days:

```python
agent.review_commits(
    days=7,                       # Last 7 days
    max_commits=50,
    start_from=0
)
```

### 4. Skip Already Reviewed Commits

If you only want new reviews:

```python
agent.review_commits(
    days=None,
    max_commits=20,
    skip_existing=True,           # Skip commits with AI reviews
    delete_old_comments=False,    # Don't delete existing reviews
    start_from=0
)
```

---

## 📝 Review Structure

Each AI review includes:

### 1. **Summary** (2-3 sentences)
- What the commit accomplishes
- Commit message quality assessment

### 2. **Code Quality** ⭐
- Readability and maintainability
- Naming conventions
- Code structure
- Documentation quality

### 3. **Potential Issues** ⚠️
- Bugs and edge cases
- Security vulnerabilities
- Performance concerns
- Error handling gaps

### 4. **Best Practices** 💡
- Industry standards adherence
- Design patterns usage
- Code reusability
- Testing considerations

### 5. **Recommendations** 🚀
- Specific improvements
- Refactoring suggestions
- Alternative approaches

---

## 🐛 Troubleshooting

### Problem: "Missing GITHUB_TOKEN or GITHUB_REPO"

**Solution:**
- Verify `.env` file exists in the project root
- Check that all variables are set correctly
- Ensure no extra spaces or quotes around values

```bash
# Check if .env file exists
ls -la .env

# Verify contents
cat .env
```

### Problem: "API rate limit exceeded"

**Solution:**
- **GitHub:** Wait a few minutes, then retry
- **Gemini:** Free tier = 50 requests/day, wait 24 hours or upgrade

```python
# Reduce batch size
max_commits=10  # Review fewer commits
```

### Problem: "Invalid API key"

**Solutions:**
- Regenerate your Gemini API key
- Ensure no extra spaces in `.env` file
- Verify API is activated in Google AI Studio

### Problem: "list index out of range"

**Solution:**
- Check that your repository has commits
- Verify `start_from` is less than total commits
- Ensure your GitHub token has correct permissions

### Problem: SSL Warning (urllib3)

This is a **warning** (not an error) and can be ignored. The script will still work correctly.

---

## 📊 API Limits & Quotas

### Gemini API (Free Tier)

| Limit | Value |
|-------|-------|
| Requests per day | 50 |
| Requests per minute | 2 |
| Input tokens | 32,767 per request |
| Output tokens | 8,192 per request |

**Strategies:**
- Review in batches of 20-30 commits
- Use `start_from` to resume next day
- Consider upgrading for larger projects

### GitHub API

| Limit | Value |
|-------|-------|
| Authenticated requests/hour | 5,000 |
| Core API rate | Very high |

**Note:** GitHub limits are generous; Gemini is typically the bottleneck.

---

## 💡 Examples

### Example 1: Review All Commits in Batches

**Day 1** (commits 1-20):
```bash
# Edit commit_reviewer.py: start_from=0
python commit_reviewer.py
```

**Day 2** (commits 21-40):
```bash
# Edit commit_reviewer.py: start_from=20
python commit_reviewer.py
```

**Day 3** (commits 41-60):
```bash
# Edit commit_reviewer.py: start_from=40
python commit_reviewer.py
```

### Example 2: Review Only New Commits

```python
agent.review_commits(
    days=1,                       # Last 24 hours
    max_commits=20,
    skip_existing=True,
    start_from=0
)
```

### Example 3: Re-review Specific Range

To review commits 50-70:

```python
agent.review_commits(
    days=None,
    max_commits=20,
    skip_existing=False,
    delete_old_comments=True,
    start_from=50
)
```

---

## 📈 Output Example

```
============================================================
🚀 Starting AI Commit Review Agent
============================================================
✓ Connected to GitHub repo: username/repo-name
✓ Gemini AI model initialized: gemini-2.0-flash-exp

⚙️  Configuration:
   - Reviewing: 20 commits at a time
   - Starting from: Commit #0 (first commit)
   - Delete old AI comments: YES
   - Skip existing reviews: NO

📥 Fetching all commits...
✓ Found 110 commits to review

📊 Commit Range: 1 to 20 (out of 110 total)

[1/110] 📝 Reviewing commit: abc1234
   Message: Add user authentication feature
   Author: Your Name
   🤖 Analyzing with Gemini AI...
   🗑️  Deleted 1 old AI comment(s)
   ✓ Comment posted successfully

[2/110] 📝 Reviewing commit: def5678
   ...

============================================================
✅ Review Complete!
   Reviewed: 20 commits
   Skipped: 0 commits
============================================================
```

---

## 🔐 Security Notes

⚠️ **NEVER commit your `.env` file to GitHub!**

The `.gitignore` file is configured to exclude:
- `.env` (contains secrets)
- `venv/` (virtual environment)
- `__pycache__/` (Python cache)

**Best Practices:**
- Rotate API keys regularly
- Use tokens with minimal required scopes
- Store credentials securely
- Enable 2FA on GitHub account

---

## 🛠️ Project Structure

```
AGENT/
├── commit_reviewer.py      # Main agent script
├── review_batch.py         # Batch review helper
├── requirements.txt        # Python dependencies
├── .env                    # Your credentials (DO NOT COMMIT)
├── .env.example           # Template for credentials
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── venv/                  # Virtual environment (auto-generated)
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2025 AI Commit Reviewer

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 🙏 Acknowledgments

- **Google Gemini AI** - Powerful language model for code analysis
- **PyGithub** - Excellent GitHub API wrapper
- **GitHub API** - Robust platform integration

---

## 📞 Support

Having issues? Try these resources:

1. **Check [Troubleshooting](#troubleshooting)** section above
2. **Gemini API Docs**: https://ai.google.dev/docs
3. **GitHub API Docs**: https://docs.github.com/rest
4. **PyGithub Docs**: https://pygithub.readthedocs.io/

---

## 🚀 Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with valid credentials
- [ ] GitHub token has `repo` scope
- [ ] Gemini API key is active
- [ ] Repository name is correct in `.env`
- [ ] Ready to run: `python commit_reviewer.py`

---

**Made with ❤️ using Google Gemini 2.5 Flash**

*Last updated: October 29, 2025*
