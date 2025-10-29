# Advanced Instagram Scraper - Setup Guide

## 🚀 Features

This advanced Instagram scraper includes sophisticated anti-detection measures:

- **🌐 Residential Proxy Rotation** - Rotate through proxy pool automatically
- **🔒 TLS Fingerprint Rotation** - Mimic real Chrome/Firefox browsers
- **📋 Correct Header Ordering** - Match genuine browser request patterns
- **🤖 Human Behavior Simulation** - Random delays, mouse movements, scrolling
- **⏱️ Smart Rate Limiting** - Avoid rate limits with intelligent delays
- **🎭 Browser Fingerprinting** - Multiple browser profiles for rotation
- **📡 GraphQL API Support** - Direct API calls when possible
- **🔄 Fallback Methods** - Multiple extraction strategies

## 📋 Prerequisites

1. **Instagram App ID and Doc ID** (you need to provide these)
2. **Python 3.8+**
3. **Residential Proxy Pool** (optional but recommended)

## 🔧 Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Playwright browsers:**
   ```bash
   playwright install
   ```

## 🎯 Getting Instagram App ID and Doc ID

### Method 1: Browser Developer Tools
1. Open Instagram in Chrome/Firefox
2. Open Developer Tools (F12)
3. Go to Network tab
4. Navigate to a profile page
5. Look for GraphQL requests in network tab
6. Find requests containing:
   - `app_id` parameter (Instagram App ID)
   - `doc_id` parameter (Document ID for profile queries)

### Method 2: From Instagram Source
1. View page source of Instagram
2. Search for `"APP_ID"` or `"appId"`
3. Search for `"doc_id"` in GraphQL queries

### Example Values (these change frequently):
```
App ID: 936619743392459
Doc ID: 8896825520378301 (for user profile queries)
```

## 🚀 Usage

### Basic Usage
```bash
# Interactive mode (recommended for first use)
python main_scraper.py

# Single profile
python main_scraper.py username

# Multiple profiles
python main_scraper.py user1 user2 user3

# Help
python main_scraper.py --help
```

### Interactive Setup
When you run the scraper, it will prompt for:

1. **Instagram App ID** - Get from Instagram GraphQL requests
2. **Instagram Doc ID** - Get from profile query requests
3. **Proxy Pool** (optional) - List of residential proxies

### Proxy Format
```
http://username:password@proxy-server:port
socks5://username:password@proxy-server:port
```

## 📊 Output

The scraper creates JSON files with comprehensive profile data:

```json
{
  "username": "example_user",
  "full_name": "Example User",
  "biography": "Bio text...",
  "followers_count": 1000,
  "following_count": 500,
  "posts_count": 100,
  "profile_pic_url": "https://...",
  "is_private": false,
  "is_verified": true,
  "recent_media": [
    {
      "id": "media_id",
      "shortcode": "ABC123",
      "display_url": "https://...",
      "is_video": false,
      "caption": "Post caption...",
      "like_count": 50,
      "comment_count": 10,
      "taken_at_timestamp": 1634567890,
      "dimensions": {"height": 1080, "width": 1080}
    }
  ]
}
```

## ⚙️ Configuration

### Rate Limiting
Edit `scraping_config.py` to adjust:
- Request delays (2-8 seconds default)
- Burst limits (3 requests before cooldown)
- Proxy rotation frequency (every 5 requests)

### Browser Profiles
The scraper rotates between:
- Chrome Latest (Windows)
- Firefox Latest (Windows)
- Chrome Mobile (iOS)

### Human Behavior
Simulates:
- Random mouse movements
- Scroll delays (0.5-2.1 seconds)
- Click delays (0.3-1.1 seconds)
- Typing variations

## 🛡️ Anti-Detection Features

### TLS Fingerprinting
- Rotates cipher suites to match real browsers
- Correct HTTP/2 frame ordering
- Proper TLS extensions

### HTTP Headers
- Correct header ordering for each browser type
- Realistic Accept headers
- Proper User-Agent rotation
- CSRF token handling

### Behavioral Patterns
- Human-like request timing
- Random delays between actions
- Mouse movements and scrolling
- Realistic viewport sizes

## 🔍 Troubleshooting

### Common Issues

1. **"No App ID/Doc ID" Error**
   - Get current values from Instagram's network requests
   - These change frequently, so check regularly

2. **Rate Limited**
   - Increase delays in configuration
   - Add more residential proxies
   - Reduce concurrent requests

3. **Proxy Issues**
   - Verify proxy credentials
   - Test proxy connectivity
   - Use high-quality residential proxies

4. **Browser Errors**
   - Run `playwright install` again
   - Check system requirements
   - Try headless=False for debugging

### Debug Mode
Set `headless=False` in `advanced_scraper.py` to see browser actions.

## 📝 Legal Notice

- This tool is for educational purposes
- Respect Instagram's robots.txt and Terms of Service
- Use reasonable rate limits
- Consider data privacy laws (GDPR, CCPA)
- Don't overload Instagram's servers

## 🔄 Updates

Instagram frequently changes their API structure. You may need to:
- Update App ID and Doc ID values
- Adjust GraphQL query parameters
- Update header patterns
- Modify extraction logic

## 🎯 Best Practices

1. **Use residential proxies** for better success rates
2. **Rotate credentials** if scraping large volumes
3. **Monitor for changes** in Instagram's structure
4. **Respect rate limits** to avoid detection
5. **Use realistic delays** to mimic human behavior