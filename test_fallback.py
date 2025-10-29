#!/usr/bin/env python3
"""
Test Instagram scraper with page scraping fallback only
"""

import asyncio
import json
from advanced_scraper import AdvancedInstagramScraper

async def test_fallback_scraping():
    """Test scraping with page scraping fallback"""
    
    print("🧪 Testing Instagram Scraper - Page Scraping Fallback")
    print("=" * 60)
    
    # Basic setup (doc IDs won't be used for fallback)
    app_id = "936619743392459"
    doc_ids = {}  # Empty - will force fallback
    
    print(f"🔧 App ID: {app_id}")
    print(f"📋 Using page scraping fallback only")
    print(f"🌐 Direct connection")
    print()
    
    # Test usernames
    test_usernames = ["samantharuthprabhuoffl", "instagram", "virat.kohli"]
    
    try:
        # Create scraper instance
        scraper = AdvancedInstagramScraper(
            app_id=app_id,
            doc_ids=doc_ids,
            proxy_pool=None
        )
        
        # Setup browser
        await scraper.setup_browser()
        
        for username in test_usernames:
            print(f"🎯 Testing fallback scrape for @{username}")
            
            # Test fallback scraping directly
            profile_data = await scraper.scrape_profile_fallback(username)
            
            if profile_data and profile_data.get("username"):
                print(f"✅ SUCCESS: Fallback scraping worked for @{username}")
                print(f"  Username: {profile_data.get('username', 'N/A')}")
                print(f"  Full Name: {profile_data.get('full_name', 'N/A')}")
                print(f"  Bio: {profile_data.get('biography', 'N/A')[:50]}...")
                
                # Save fallback results
                filename = f"fallback_{username}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(profile_data, f, indent=2, ensure_ascii=False)
                print(f"💾 Fallback data saved to: {filename}")
                
            else:
                print(f"❌ FAILED: Fallback scraping failed for @{username}")
                if profile_data:
                    print(f"Error: {profile_data}")
            
            print()
        
        # Clean up
        await scraper.close()
        
    except Exception as e:
        print(f"❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_fallback_scraping())