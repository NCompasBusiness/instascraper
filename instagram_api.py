# import requests
# import urllib.parse
# import json
# from typing import Optional, Dict, Any
# from config import (
#     INSTAGRAM_APP_ID, INSTAGRAM_APP_SECRET, INSTAGRAM_REDIRECT_URI,
#     INSTAGRAM_AUTHORIZE_URL, INSTAGRAM_TOKEN_URL, INSTAGRAM_API_BASE_URL,
#     INSTAGRAM_SCOPES, validate_config
# )


# class InstagramAPI:
#     def __init__(self):
#         validate_config()
#         self.app_id = INSTAGRAM_APP_ID
#         self.app_secret = INSTAGRAM_APP_SECRET
#         self.redirect_uri = INSTAGRAM_REDIRECT_URI
#         self.access_token = None

#     def get_authorization_url(self) -> str:
#         """Generate the authorization URL for the user to authenticate."""
#         params = {
#             'client_id': self.app_id,
#             'redirect_uri': self.redirect_uri,
#             'scope': INSTAGRAM_SCOPES,
#             'response_type': 'code'
#         }
        
#         url = f"{INSTAGRAM_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"
#         return url

#     def exchange_code_for_token(self, authorization_code: str) -> Optional[str]:
#         """Exchange authorization code for access token."""
#         data = {
#             'client_id': self.app_id,
#             'client_secret': self.app_secret,
#             'grant_type': 'authorization_code',
#             'redirect_uri': self.redirect_uri,
#             'code': authorization_code
#         }

#         try:
#             response = requests.post(INSTAGRAM_TOKEN_URL, data=data)
#             response.raise_for_status()
            
#             token_data = response.json()
#             self.access_token = token_data.get('access_token')
#             return self.access_token
#         except requests.exceptions.RequestException as e:
#             print(f"❌ Error exchanging code for token: {e}")
#             return None

#     def set_access_token(self, token: str):
#         """Set the access token manually."""
#         self.access_token = token

#     def get_user_profile(self) -> Optional[Dict[str, Any]]:
#         """Get the authenticated user's profile information."""
#         if not self.access_token:
#             print("❌ No access token available. Please authenticate first.")
#             return None

#         url = f"{INSTAGRAM_API_BASE_URL}/me"
#         params = {
#             'fields': 'id,username,account_type,media_count',
#             'access_token': self.access_token
#         }

#         try:
#             response = requests.get(url, params=params)
#             response.raise_for_status()
#             return response.json()
#         except requests.exceptions.RequestException as e:
#             print(f"❌ Error fetching user profile: {e}")
#             return None

#     def get_user_media(self, limit: int = 5) -> Optional[Dict[str, Any]]:
#         """Get the authenticated user's media."""
#         if not self.access_token:
#             print("❌ No access token available. Please authenticate first.")
#             return None

#         url = f"{INSTAGRAM_API_BASE_URL}/me/media"
#         params = {
#             'fields': 'id,caption,media_type,media_url,permalink,thumbnail_url,timestamp',
#             'limit': limit,
#             'access_token': self.access_token
#         }

#         try:
#             response = requests.get(url, params=params)
#             response.raise_for_status()
#             return response.json()
#         except requests.exceptions.RequestException as e:
#             print(f"❌ Error fetching user media: {e}")
#             return None

#     def get_media_details(self, media_id: str) -> Optional[Dict[str, Any]]:
#         """Get detailed information about a specific media item."""
#         if not self.access_token:
#             print("❌ No access token available. Please authenticate first.")
#             return None

#         url = f"{INSTAGRAM_API_BASE_URL}/{media_id}"
#         params = {
#             'fields': 'id,caption,media_type,media_url,permalink,thumbnail_url,timestamp,like_count,comments_count',
#             'access_token': self.access_token
#         }

#         try:
#             response = requests.get(url, params=params)
#             response.raise_for_status()
#             return response.json()
#         except requests.exceptions.RequestException as e:
#             print(f"❌ Error fetching media details: {e}")
#             return None