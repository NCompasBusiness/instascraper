"""
Advanced Instagram Scraper - Main Application
Supports residential proxy rotation, TLS fingerprinting, and anti-detection measures
"""

import asyncio
import json
import sys
from typing import List
from advanced_scraper import InstagramScraperContext

class InstagramScraperApp:
    """Main application class for Instagram scraping"""
    
    def __init__(self):
        self.app_id = ""
        self.doc_ids = {}
        self.proxy_pool = []
    
    def setup_credentials(self):
        """Setup Instagram app credentials"""
        print("🔧 Instagram Scraper Setup")
        print("=" * 50)
        
        # Use your provided credentials
        self.app_id = "936619743392459"
        print(f"✅ App ID: {self.app_id}")
        
        # Configure doc_ids - using more generic/stable ones
        self.doc_ids = {
            'user_timeline': '8c2a529969ee035a5063f2fc8602a0fd',    # More stable timeline endpoint
            'user_discovery': '9884838111608092',    # Discovery chaining (yours)
            'user_profile': '7c16654f22c819fb63d1183034a5162f',     # Profile info endpoint
            'user_timeline_alt': '31850238601258116',   # Your timeline endpoint as backup
        }
        
        print(f"\n📋 Doc ID Configuration:")
        print(f"✅ User Timeline: {self.doc_ids['user_timeline']}")
        print(f"✅ Timeline Alt: {self.doc_ids['user_timeline_alt']}")  
        print(f"✅ User Discovery: {self.doc_ids['user_discovery']}")
        print(f"⚠️ Profile Data: Not configured (will use fallback)")
        print(f"⚠️ Other endpoints: Not configured")
        
        print(f"\n💡 This configuration will extract:")
        print(f"  • User posts and media content")
        print(f"  • Captions, likes, comments")
        print(f"  • Image/video URLs")
        print(f"  • Carousel media")
        print(f"  • Basic profile info from posts")
        
        return True
    
    def setup_proxies(self):
        """Setup residential proxy pool"""
        print("\n🌐 Proxy Configuration (Optional)")
        print("=" * 50)
        print("Enter residential proxy URLs (format: http://user:pass@proxy:port)")
        print("Press Enter without input to finish")
        
        proxies = []
        while True:
            proxy = input(f"Proxy {len(proxies) + 1}: ").strip()
            if not proxy:
                break
            proxies.append(proxy)
        
        if proxies:
            self.proxy_pool = proxies
            print(f"✅ Added {len(proxies)} proxies")
        else:
            print("ℹ️ No proxies configured - using direct connection")
        
        return True
    
    async def scrape_single_profile(self, username: str) -> bool:
        """Scrape a single Instagram profile"""
        try:
            async with InstagramScraperContext(self.app_id, self.doc_ids, self.proxy_pool) as scraper:
                profile_data = await scraper.scrape_user_comprehensive(username)
                
                if profile_data and 'profile_data' in profile_data:
                    profile_info = profile_data['profile_data']
                    
                    # Save to file
                    filename = f"instagram_{username}_{int(asyncio.get_event_loop().time())}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(profile_data, f, indent=2, ensure_ascii=False)
                    
                    print(f"\n📊 Profile Data for @{username}")
                    print("=" * 50)
                    print(f"Username: {profile_info.get('username', 'N/A')}")
                    print(f"Full Name: {profile_info.get('full_name', 'N/A')}")
                    print(f"Followers: {profile_info.get('followers_count', 0):,}")
                    print(f"Following: {profile_info.get('following_count', 0):,}")
                    print(f"Posts: {profile_info.get('posts_count', 0):,}")
                    print(f"Private: {'Yes' if profile_info.get('is_private') else 'No'}")
                    print(f"Verified: {'Yes' if profile_info.get('is_verified') else 'No'}")
                    print(f"Recent Media: {len(profile_info.get('recent_media', []))} items")
                    print(f"Data Sources: {', '.join(profile_info.get('extraction_source', []))}")
                    print(f"\n💾 Data saved to: {filename}")
                    
                    return True
                else:
                    print(f"❌ Failed to scrape @{username}")
                    return False
                    
        except Exception as e:
            print(f"❌ Error scraping @{username}: {e}")
            return False
    
    async def scrape_multiple_profiles(self, usernames: List[str]):
        """Scrape multiple Instagram profiles"""
        print(f"\n🎯 Scraping {len(usernames)} profiles...")
        
        results = {
            'successful': [],
            'failed': []
        }
        
        for i, username in enumerate(usernames, 1):
            print(f"\n[{i}/{len(usernames)}] Processing @{username}")
            
            success = await self.scrape_single_profile(username)
            
            if success:
                results['successful'].append(username)
            else:
                results['failed'].append(username)
            
            # Progress update
            print(f"Progress: {i}/{len(usernames)} ({(i/len(usernames)*100):.1f}%)")
        
        # Summary
        print(f"\n📋 Scraping Summary")
        print("=" * 50)
        print(f"✅ Successful: {len(results['successful'])}")
        print(f"❌ Failed: {len(results['failed'])}")
        
        if results['failed']:
            print(f"\n❌ Failed profiles:")
            for username in results['failed']:
                print(f"  - @{username}")
    
    def print_usage(self):
        """Print usage instructions"""
        print("Advanced Instagram Scraper")
        print("=" * 50)
        print("Features:")
        print("• Residential proxy rotation")
        print("• TLS fingerprint rotation")
        print("• Proper HTTP header ordering")
        print("• Human-like behavior simulation")
        print("• Rate limiting protection")
        print("• Anti-detection measures")
        print("")
        print("Usage:")
        print("  python main_scraper.py                    # Interactive mode")
        print("  python main_scraper.py username           # Single profile")
        print("  python main_scraper.py user1 user2 user3  # Multiple profiles")
        print("")
        print("Requirements:")
        print("• Instagram App ID and Doc ID")
        print("• Optional: Residential proxy pool")
        print("• Playwright browser automation")
    
    async def run_interactive_mode(self):
        """Run in interactive mode"""
        print("🤖 Interactive Mode")
        print("=" * 50)
        
        while True:
            username = input("\nEnter Instagram username (or 'quit' to exit): ").strip()
            
            if username.lower() in ['quit', 'exit', 'q']:
                break
            
            if not username:
                continue
            
            # Remove @ if present
            if username.startswith('@'):
                username = username[1:]
            
            await self.scrape_single_profile(username)
    
    async def main(self):
        """Main application entry point"""
        try:
            # Setup credentials
            if not self.setup_credentials():
                return
            
            # Setup proxies
            self.setup_proxies()
            
            # Parse command line arguments
            if len(sys.argv) == 1:
                # Interactive mode
                await self.run_interactive_mode()
            elif len(sys.argv) == 2 and sys.argv[1] in ['-h', '--help']:
                # Help
                self.print_usage()
            else:
                # Command line usernames
                usernames = [arg.lstrip('@') for arg in sys.argv[1:]]
                await self.scrape_multiple_profiles(usernames)
            
        except KeyboardInterrupt:
            print("\n\n⏹️ Scraping interrupted by user")
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")

def main():
    """Entry point"""
    app = InstagramScraperApp()
    asyncio.run(app.main())

if __name__ == "__main__":
    main()