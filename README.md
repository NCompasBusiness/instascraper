# Instagram Scraper - Official API Version

A Python application that retrieves Instagram profile data using the official Instagram Basic Display API.

## ⚠️ Important Update
This scraper has been updated to use Instagram's official API instead of web scraping. This ensures:
- ✅ Reliable access to data
- ✅ Compliance with Instagram's terms of service
- ✅ No rate limiting issues from web scraping
- ⚠️ **Note**: Can only access your own Instagram data (API limitation)

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Instagram app credentials** (see [SETUP.md](SETUP.md) for detailed instructions)

3. **Run the scraper:**
   ```bash
   python scraper.py
   ```

## Features

- 🔐 OAuth authentication with Instagram
- 📊 Profile information retrieval
- 📸 Recent posts data
- 💾 Access token management
- 🛡️ Official API compliance

## Usage Examples

```bash
# Interactive authentication (first time)
python scraper.py

# Use saved access token
python scraper.py --token YOUR_ACCESS_TOKEN

# Show help
python scraper.py --help
```

## Setup Required

This application requires setting up an Instagram app through Facebook Developers. See [SETUP.md](SETUP.md) for complete setup instructions.

## Output Format

```json
{
  "username": "your_username",
  "user_id": "12345",
  "account_type": "PERSONAL",
  "media_count": 150,
  "recent_posts": [
    {
      "id": "media_id",
      "caption": "Post caption",
      "media_type": "IMAGE",
      "media_url": "https://...",
      "permalink": "https://instagram.com/p/...",
      "timestamp": "2025-10-09T...",
      "likes": 25,
      "comments": 5
    }
  ]
}
```

## Requirements

- Python 3.7+
- Instagram account
- Facebook Developer account
- Instagram app credentials

See [requirements.txt](requirements.txt) for Python package dependencies.
