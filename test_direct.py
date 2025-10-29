#!/usr/bin/env python3
"""
Test Instagram scraper with direct connection (no residential proxies)
"""

import asyncio
import json
from advanced_scraper import AdvancedInstagramScraper

async def test_direct_scraping():
    """Test scraping with direct connection"""
    
    print("🧪 Testing Instagram Scraper - Direct Connection")
    print("=" * 60)
    
    # Instagram credentials from your network capture
    app_id = "936619743392459"
    doc_ids = {
        'user_timeline': '31850238601258116',    # User timeline/posts (updated)
        'user_discovery': '9884838111608092',    # Discovery chaining
        'user_timeline_alt': '25226599896969621', # Alternative timeline endpoint  
    }
    
    print(f"🔧 App ID: {app_id}")
    print(f"📋 Doc IDs: {len(doc_ids)} configured")
    print(f"🌐 Proxy: Direct connection (no residential proxies)")
    print()
    
    # Test username
    test_username = "virat.kohli"
    
    try:
        # Create scraper instance with no proxy pool (direct connection)
        scraper = AdvancedInstagramScraper(
            app_id=app_id,
            doc_ids=doc_ids,
            proxy_pool=None  # No proxies - direct connection
        )
        
        print(f"🎯 Testing scrape for @{test_username}")
        print()
        
        # Initialize browser
        await scraper.setup_browser()
        
        # Test profile scraping
        profile_data = await scraper.scrape_profile(test_username)
        
        if profile_data and profile_data.get("username"):
            print(f"✅ SUCCESS: Profile scraped for @{test_username}")
            print(f"📊 Profile Data:")
            print(f"  Username: {profile_data.get('username', 'N/A')}")
            print(f"  Full Name: {profile_data.get('full_name', 'N/A')}")
            print(f"  Followers: {profile_data.get('followers_count', 0):,}")
            print(f"  Following: {profile_data.get('following_count', 0):,}")
            print(f"  Posts: {profile_data.get('posts_count', 0):,}")
            print(f"  Private: {'Yes' if profile_data.get('is_private') else 'No'}")
            print(f"  Verified: {'Yes' if profile_data.get('is_verified') else 'No'}")
            print(f"  Recent Media: {len(profile_data.get('recent_media', []))} items")
            
            # Save test results
            filename = f"test_direct_{test_username}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            print(f"💾 Data saved to: {filename}")
            
        else:
            print(f"❌ FAILED: Could not scrape @{test_username}")
            if profile_data:
                print(f"Error: {profile_data.get('error', 'Unknown error')}")
        
        # Clean up
        await scraper.close()
        
    except Exception as e:
        print(f"❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_direct_scraping())