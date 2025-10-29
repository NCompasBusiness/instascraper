# import os
# from dotenv import load_dotenv

# # Load environment variables from .env file
# load_dotenv()

# # Instagram Basic Display API Configuration
# INSTAGRAM_APP_ID = os.getenv('INSTAGRAM_APP_ID')
# INSTAGRAM_APP_SECRET = os.getenv('INSTAGRAM_APP_SECRET')
# INSTAGRAM_REDIRECT_URI = os.getenv('INSTAGRAM_REDIRECT_URI', 'https://localhost:8000/auth')

# # Instagram API endpoints
# INSTAGRAM_AUTHORIZE_URL = "https://api.instagram.com/oauth/authorize"
# INSTAGRAM_TOKEN_URL = "https://api.instagram.com/oauth/access_token"
# INSTAGRAM_API_BASE_URL = "https://graph.instagram.com"

# # Required scopes
# INSTAGRAM_SCOPES = "user_profile,user_media"

# def validate_config():
#     """Validate that all required configuration is present."""
#     if not INSTAGRAM_APP_ID:
#         raise ValueError("INSTAGRAM_APP_ID is required. Please set it in your .env file.")
#     if not INSTAGRAM_APP_SECRET:
#         raise ValueError("INSTAGRAM_APP_SECRET is required. Please set it in your .env file.")
#     return True