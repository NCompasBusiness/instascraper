# import json
# import sys
# import webbrowser
# import time
# from instagram_api import InstagramAPI


# def interactive_auth(api: InstagramAPI) -> bool:
#     """Handle interactive authentication flow."""
#     print("🔐 Instagram Authentication Required")
#     print("=" * 50)
    
#     # Get authorization URL
#     auth_url = api.get_authorization_url()
#     print(f"1. Opening authorization URL in your browser...")
#     print(f"   URL: {auth_url}")
    
#     # Open URL in browser
#     webbrowser.open(auth_url)
    
#     print("\n2. After authorization, Instagram will redirect you to your redirect URI.")
#     print("3. Copy the 'code' parameter from the redirect URL.")
#     print("   Example: https://localhost:8000/auth?code=XXXXXXXXXXXXXXX")
    
#     # Get authorization code from user
#     auth_code = input("\n4. Enter the authorization code: ").strip()
    
#     if not auth_code:
#         print("❌ No authorization code provided.")
#         return False
    
#     # Exchange code for token
#     print("🔄 Exchanging code for access token...")
#     access_token = api.exchange_code_for_token(auth_code)
    
#     if access_token:
#         print("✅ Authentication successful!")
#         print(f"💾 Access Token: {access_token}")
#         print("\n💡 Save this token securely. You can use it directly with --token parameter.")
#         return True
#     else:
#         print("❌ Authentication failed.")
#         return False


# def get_instagram_data_api(access_token: str = None) -> dict:
#     """Get Instagram data using the official API."""
#     api = InstagramAPI()
    
#     if access_token:
#         api.set_access_token(access_token)
#     else:
#         # Interactive authentication
#         if not interactive_auth(api):
#             return None
    
#     print("\n📊 Fetching profile data...")
    
#     # Get user profile
#     profile_data = api.get_user_profile()
#     if not profile_data:
#         return None
    
#     # Get user media
#     media_data = api.get_user_media(limit=5)
    
#     # Format the response similar to the old scraper
#     result = {
#         "username": profile_data.get("username", "N/A"),
#         "user_id": profile_data.get("id", "N/A"),
#         "account_type": profile_data.get("account_type", "N/A"),
#         "media_count": profile_data.get("media_count", 0),
#         "recent_posts": []
#     }
    
#     # Process recent media
#     if media_data and "data" in media_data:
#         for media in media_data["data"]:
#             # Get detailed info for each media item
#             detailed_media = api.get_media_details(media["id"])
#             if detailed_media:
#                 post = {
#                     "id": detailed_media.get("id", "N/A"),
#                     "caption": detailed_media.get("caption", ""),
#                     "media_type": detailed_media.get("media_type", "N/A"),
#                     "media_url": detailed_media.get("media_url", "N/A"),
#                     "permalink": detailed_media.get("permalink", "N/A"),
#                     "timestamp": detailed_media.get("timestamp", "N/A"),
#                     "likes": detailed_media.get("like_count", 0),
#                     "comments": detailed_media.get("comments_count", 0),
#                 }
#                 result["recent_posts"].append(post)
    
#     return result


# def print_usage():
#     """Print usage instructions."""
#     print("Instagram Scraper - Official API Version")
#     print("=" * 40)
#     print("Usage:")
#     print("  python scraper.py                    # Interactive authentication")
#     print("  python scraper.py --token TOKEN     # Use existing access token")
#     print("")
#     print("Setup Instructions:")
#     print("1. Create an Instagram app at https://developers.facebook.com/apps/")
#     print("2. Copy .env.example to .env and fill in your app credentials")
#     print("3. Run the script for interactive authentication")


# if __name__ == "__main__":
#     try:
#         # Parse command line arguments
#         if len(sys.argv) > 1:
#             if sys.argv[1] in ["-h", "--help"]:
#                 print_usage()
#                 sys.exit(0)
#             elif sys.argv[1] == "--token" and len(sys.argv) > 2:
#                 access_token = sys.argv[2]
#                 data = get_instagram_data_api(access_token)
#             else:
#                 print("❌ Invalid arguments.")
#                 print_usage()
#                 sys.exit(1)
#         else:
#             # Interactive mode
#             data = get_instagram_data_api()
        
#         if data:
#             print("\n📋 Profile Data:")
#             print("=" * 50)
#             print(json.dumps(data, indent=2))
#         else:
#             print("❌ Failed to retrieve data.")
#             sys.exit(1)
            
#     except ImportError as e:
#         print(f"❌ Missing dependencies: {e}")
#         print("Run: pip install -r requirements.txt")
#         sys.exit(1)
#     except ValueError as e:
#         print(f"❌ Configuration error: {e}")
#         print("\n💡 Setup Help:")
#         print("1. You need both INSTAGRAM_APP_ID and INSTAGRAM_APP_SECRET")
#         print("2. Create your own Instagram app at https://developers.facebook.com/apps/")
#         print("3. Copy .env.example to .env and fill in YOUR app credentials")
#         print("4. Follow the complete setup guide in SETUP.md")
#         sys.exit(1)
#     except KeyboardInterrupt:
#         print(f"\n\n⏹️ Authentication cancelled by user.")
#         sys.exit(0)
#     except Exception as e:
#         print(f"❌ Unexpected error: {e}")
#         sys.exit(1)


import requests
import json
from bs4 import BeautifulSoup

def get_influencer_data(username):
    url = f"https://www.instagram.com/{username}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("❌ Failed to fetch profile page.")
        return None

    # Extract embedded JSON data
    soup = BeautifulSoup(response.text, "html.parser")
    script_tag = soup.find("script", string=lambda t: t and "window._sharedData" in t)

    if not script_tag:
        print("⚠️ Could not find JSON data.")
        
        # Debug information
        print("\n🔍 Debug Info:")
        if "login" in response.text.lower():
            print("- Instagram is requiring login")
        if "rate limit" in response.text.lower():
            print("- Rate limiting detected")
        
        print(f"- Response status: {response.status_code}")
        print(f"- Page title: {soup.title.string if soup.title else 'No title'}")
        print(f"- Page contains 'shared data': {'window._sharedData' in response.text}")
        print("\n💡 Instagram has likely changed their structure or is blocking scraping.")
        return None

    json_text = script_tag.string.split(" = ", 1)[1].rstrip(";")
    data = json.loads(json_text)

    # Navigate JSON structure
    try:
        user = data["entry_data"]["ProfilePage"][0]["graphql"]["user"]
    except (KeyError, IndexError):
        print("⚠️ User data not found.")
        return None

    # Extract details
    profile_data = {
        "username": user["username"],
        "full_name": user["full_name"],
        "bio": user["biography"],
        "followers": user["edge_followed_by"]["count"],
        "following": user["edge_follow"]["count"],
        "profile_pic_url": user["profile_pic_url_hd"],
        "media": []
    }

    # Extract media URLs (posts)
    for post in user["edge_owner_to_timeline_media"]["edges"]:
        node = post["node"]
        profile_data["media"].append({
            "id": node["id"],
            "type": "Video" if node["is_video"] else "Image",
            "caption": node["edge_media_to_caption"]["edges"][0]["node"]["text"] if node["edge_media_to_caption"]["edges"] else "",
            "url": node["display_url"],
            "timestamp": node["taken_at_timestamp"]
        })

    return profile_data


if __name__ == "__main__":
    username = input("Enter influencer username: ").strip()
    data = get_influencer_data(username)

    if data:
        print(json.dumps(data, indent=2))

