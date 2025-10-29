# Instagram Scraper - Official API Setup Guide

## Overview
This Instagram scraper has been updated to use the official Instagram Basic Display API instead of web scraping. This ensures reliable access to Instagram data while complying with Instagram's terms of service.

## Prerequisites
- Instagram account
- Facebook Developer account
- Python 3.7+

## Setup Instructions

### 1. Create a Facebook App
1. Go to [Facebook Developers](https://developers.facebook.com/apps/)
2. Click "Create App"
3. Choose "Consumer" as the app type
4. Fill in your app details:
   - App Name: `Instagram Scraper` (or any name you prefer)
   - App Contact Email: Your email
5. Click "Create App"

### 2. Add Instagram Basic Display Product
1. In your app dashboard, click "Add Product"
2. Find "Instagram Basic Display" and click "Set Up"
3. Click "Create New App" in the Instagram Basic Display section

### 3. Configure Instagram Basic Display
1. Go to Instagram Basic Display > Basic Display
2. In "Instagram App ID" and "Instagram App Secret" - note these values
3. Add a redirect URI: `https://localhost:8000/auth`
4. Under "User Token Generator", add your Instagram account for testing

### 4. Configure Your Application
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` file with your app credentials:
   ```
   INSTAGRAM_APP_ID=your_app_id_here
   INSTAGRAM_APP_SECRET=your_app_secret_here
   INSTAGRAM_REDIRECT_URI=https://localhost:8000/auth
   ```

### 5. Install Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Interactive Authentication (Recommended for first use)
```bash
python scraper.py
```
This will:
1. Open your browser for Instagram authorization
2. Guide you through the authentication process
3. Display your profile data
4. Provide an access token for future use

### Using Saved Access Token
```bash
python scraper.py --token YOUR_ACCESS_TOKEN_HERE
```

### Help
```bash
python scraper.py --help
```

## Important Notes

### Access Token Expiration
- Access tokens expire after 60 days
- You'll need to re-authenticate when they expire
- Long-lived tokens can be obtained (valid for 60 days) but require additional setup

### Rate Limits
- Instagram Basic Display API has rate limits
- 200 requests per hour per user
- Be mindful of these limits in your usage

### Data Available
The official API provides:
- User profile information (username, account type, media count)
- User's media (posts, photos, videos)
- Media details (captions, timestamps, engagement metrics)

**Note**: The official API only allows access to your own Instagram data, not other users' data. This is a limitation of Instagram's privacy policies.

### Privacy and Permissions
- This app can only access your own Instagram account data
- You must authorize the app each time you use it (unless using saved tokens)
- The app requests minimal permissions (user_profile, user_media)

## Troubleshooting

### Common Issues

1. **"Missing dependencies" error**
   ```bash
   pip install -r requirements.txt
   ```

2. **"INSTAGRAM_APP_ID is required" error**
   - Make sure you've created a `.env` file
   - Verify your app credentials are correct

3. **"Authentication failed" error**
   - Check your app ID and secret
   - Ensure your redirect URI matches exactly
   - Make sure your Instagram account is added to the app's test users

4. **"Rate limit exceeded" error**
   - Wait before making more requests
   - Instagram allows 200 requests per hour

### Getting Help
1. Check the [Instagram Basic Display API documentation](https://developers.facebook.com/docs/instagram-basic-display-api)
2. Verify your app setup in the Facebook Developer Console
3. Ensure your `.env` file has the correct credentials

## Security Notes
- Never commit your `.env` file to version control
- Keep your app secret secure
- Access tokens should be treated as passwords
- Consider implementing token refresh for production use