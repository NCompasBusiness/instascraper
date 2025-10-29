"""
Quick test script for Instagram scraper with your credentials
"""

import asyncio
from advanced_scraper import InstagramScraperContext

async def test_scraper():
    """Test the scraper with your provided credentials"""
    
    # Your credentials
    app_id = "936619743392459"
    doc_ids = {
        'user_timeline': '31850238601258116',    # User timeline/posts (updated)
        'user_discovery': '9884838111608092',    # Discovery chaining
        'user_timeline_alt': '25226599896969621', # Alternative timeline endpoint  
    }
    
    # Test username (use a public account)
    test_username = "instagram"  # Instagram's official account
    
    print(f"🧪 Testing Instagram Scraper")
    print(f"App ID: {app_id}")
    print(f"Target: @{test_username}")
    print(f"Doc IDs: {len([d for d in doc_ids.values() if d])} configured")
    
    try:
        async with InstagramScraperContext(app_id, doc_ids) as scraper:
            result = await scraper.scrape_user_comprehensive(test_username)
            
            if result and 'profile_data' in result:
                profile = result['profile_data']
                print(f"\n✅ Scraping successful!")
                print(f"Username: {profile.get('username', 'N/A')}")
                print(f"Full Name: {profile.get('full_name', 'N/A')}")
                print(f"Verified: {profile.get('is_verified', False)}")
                print(f"Private: {profile.get('is_private', False)}")
                print(f"Recent Posts: {len(profile.get('recent_media', []))}")
                print(f"Data Sources: {', '.join(profile.get('extraction_source', []))}")
                
                # Show first post details if available
                if profile.get('recent_media'):
                    first_post = profile['recent_media'][0]
                    print(f"\nFirst Post:")
                    print(f"  ID: {first_post.get('id', 'N/A')}")
                    print(f"  Caption: {first_post.get('caption', 'No caption')[:100]}...")
                    print(f"  Likes: {first_post.get('like_count', 0)}")
                    print(f"  Comments: {first_post.get('comment_count', 0)}")
                    print(f"  Media Items: {len(first_post.get('media_items', []))}")
                
                return True
            else:
                print(f"❌ Scraping failed - no data returned")
                return False
                
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_scraper())
    if success:
        print(f"\n🎉 Test completed successfully!")
    else:
        print(f"\n💔 Test failed - check credentials and network connection")