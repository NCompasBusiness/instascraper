#!/usr/bin/env python3
"""
Precise Instagram GraphQL scraper using exact network capture data
"""

import asyncio
import json
import urllib.parse
from playwright.async_api import async_playwright

class PreciseInstagramScraper:
    """Scraper using exact Instagram GraphQL request structure"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
        # Exact values from your network capture
        self.csrf_token = "X1FsTvxBsnKoHJHttOpjIsTesPFpMy5H"
        self.fb_dtsg = "NAfsIaRY2KEFMsjHilUTmsmMmnkmdqnP2N-XyZZRboc5rWrFZUeQJgw:17858225011064242:1760006658"
        self.lsd = "Br10VT5j7HYW9lEUyWNEeg"
        self.doc_id = "31850238601258116"
        
    async def setup_browser(self):
        """Initialize browser with exact settings"""
        playwright = await async_playwright().start()
        
        self.browser = await playwright.chromium.launch(
            headless=False,  # Show browser for debugging
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox'
            ]
        )
        
        # Create context with exact user agent
        self.context = await self.browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        )
        
        self.page = await self.context.new_page()
        
    def get_exact_headers(self, username: str):
        """Get exact headers from your network capture"""
        return {
            'accept': '*/*',
            'accept-encoding': 'gzip, deflate, br, zstd',
            'accept-language': 'en-US,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'priority': 'u=1, i',
            'referer': f'https://www.instagram.com/{username}/?hl=en',
            'sec-ch-prefers-color-scheme': 'light',
            'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
            'sec-ch-ua-full-version-list': '"Google Chrome";v="141.0.7390.78", "Not?A_Brand";v="8.0.0.0", "Chromium";v="141.0.7390.78"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-model': '""',
            'sec-ch-ua-platform': '"Windows"',
            'sec-ch-ua-platform-version': '"19.0.0"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
            'x-asbd-id': '359341',
            'x-bloks-version-id': 'd472af6df5cc606197723ed51adaa0886f926161310654a7c93600790814eba5',
            'x-csrftoken': self.csrf_token,
            'x-fb-friendly-name': 'PolarisProfilePostsQuery',
            'x-fb-lsd': self.lsd,
            'x-ig-app-id': '936619743392459',
            'x-root-field-name': 'xdt_api__v1__feed__user_timeline_graphql_connection'
        }
    
    def get_exact_payload(self, username: str):
        """Get exact payload from your network capture"""
        variables = {
            "data": {
                "count": 12,
                "include_reel_media_seen_timestamp": True,
                "include_relationship_info": True,
                "latest_besties_reel_media": True,
                "latest_reel_media": True
            },
            "username": username,
            "__relay_internal__pv__PolarisIsLoggedInrelayprovider": True
        }
        
        payload = {
            'av': '17841477748488452',
            'hl': 'en',
            '__d': 'www',
            '__user': '0',
            '__a': '1',
            '__req': '6',
            '__hs': '20384.HYP:instagram_web_pkg.2.1...0',
            'dpr': '1',
            '__ccg': 'EXCELLENT',
            '__rev': '1028820396',
            '__s': 'b8p368:93271y:4gas9l',
            '__hsi': '7564302699418948472',
            '__dyn': '7xe5WwlEnwn8K2Wmh0no6u5U4e1ZyUW3qi2K360O81nEhw2nVE4W0qa0FE2awgo1EUhwGwQwoEcE2ygao1aU2swc20EUjwGzEaE2iwNwmE2exu16w2oEGdwtU662O0Lo6-3u2WE15E6O1FwlE6PhA6bwg8rAwHxW1oxe17wcObBK4o16U4q3a13wiUS5E',
            '__csr': 'glTMF3AOEJbaFiH9FmL4RSyOQgATSFanOaJ5FkaL-iF2Ki8CiAp8Kpe8ADCA-qfCAxeu9x55iimVVAq8XF6HGHx6FeumayVkuqicgzx65WWGEujVA5bxq22765bwDgG5twFzHz8Bxa5pFEy68KcwYwAQax6ELzJ1GazpEJ12m484G1_wai1mw05rw8i8wfqF8owFw3XHGU0VK5FU2vw4Qw2DE0rBCo2Lo3Uwffw1e60Lqe0uq2hAzcE0mpwQAw0twS06yE09hU',
            '__hsdp': 'sJgH9pfnABygMCEF58mSpKvuHBDiWFwXwYzHypoWS8BjoLU9EaWxF0go4dRw21VoV01eyE',
            '__sjsp': 'sJgH9pfnABygMCEF6oBCrykGKmu-Go7yeK9BzHgCldy_wCwKxF0go4dRw',
            '__comet_req': '7',
            'fb_dtsg': self.fb_dtsg,
            'jazoest': '26517',
            'lsd': self.lsd,
            '__spin_r': '1028820396',
            '__spin_b': 'trunk',
            '__spin_t': '1761201466',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'PolarisProfilePostsQuery',
            'server_timestamps': 'true',
            'variables': json.dumps(variables),
            'doc_id': self.doc_id
        }
        
        return payload
    
    async def scrape_profile(self, username: str):
        """Scrape profile using exact request structure"""
        try:
            print(f" Scraping @{username} with exact request structure")
            
            # Navigate to Instagram first (to set cookies)
            await self.page.goto('https://www.instagram.com/', wait_until='networkidle')
            await asyncio.sleep(2)
            
            # Get exact headers and payload
            headers = self.get_exact_headers(username)
            payload = self.get_exact_payload(username)
            
            print(f" Making GraphQL request with doc_id: {self.doc_id}")
            print(f" Target username: {username}")
            
            # Make the exact GraphQL request
            response = await self.page.request.post(
                'https://www.instagram.com/graphql/query',
                headers=headers,
                data=urllib.parse.urlencode(payload)
            )
            
            print(f" Response Status: {response.status}")
            
            if response.status == 200:
                data = await response.json()
                
                # Check if we got the expected structure
                if 'data' in data and 'xdt_api__v1__feed__user_timeline_graphql_connection' in data['data']:
                    timeline_data = data['data']['xdt_api__v1__feed__user_timeline_graphql_connection']
                    
                    print(f" SUCCESS! Got timeline data")
                    print(f" Found {len(timeline_data.get('edges', []))} posts")
                    
                    # Extract profile info from posts
                    profile_info = self.extract_profile_info(data)
                    
                    # Save raw data
                    filename = f"precise_{username}_{int(asyncio.get_event_loop().time())}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    
                    print(f" Raw data saved to: {filename}")
                    
                    return profile_info
                
                else:
                    print(f" Unexpected response structure")
                    print(f"Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                    return data
            
            else:
                error_text = await response.text()
                print(f" Request failed: {response.status}")
                print(f"Error: {error_text[:500]}...")
                return None
                
        except Exception as e:
            print(f" Error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def extract_profile_info(self, data):
        """Extract clean profile info from GraphQL response"""
        try:
            timeline = data['data']['xdt_api__v1__feed__user_timeline_graphql_connection']
            edges = timeline.get('edges', [])
            
            if not edges:
                return {"error": "No posts found"}
            
            # Get user info from first post
            first_post = edges[0]['node']
            user_info = first_post['user']
            
            profile = {
                "username": user_info.get('username', 'N/A'),
                "full_name": user_info.get('full_name', 'N/A'),
                "profile_pic_url": user_info.get('profile_pic_url', ''),
                "is_verified": user_info.get('is_verified', False),
                "is_private": user_info.get('is_private', False),
                "posts_found": len(edges),
                "recent_posts": []
            }
            
            # Extract recent posts info
            for edge in edges[:5]:  # First 5 posts
                post = edge['node']
                post_info = {
                    "id": post.get('id', ''),
                    "code": post.get('code', ''),
                    "caption": post.get('caption', {}).get('text', '') if post.get('caption') else '',
                    "like_count": post.get('like_count', 0),
                    "comment_count": post.get('comment_count', 0),
                    "media_type": "carousel" if post.get('product_type') == 'carousel_container' else "single",
                    "taken_at": post.get('taken_at', 0)
                }
                profile["recent_posts"].append(post_info)
            
            return profile
            
        except Exception as e:
            print(f" Error extracting profile info: {e}")
            return {"error": str(e)}
    
    async def close(self):
        """Close browser"""
        if self.browser:
            await self.browser.close()

async def test_precise_scraping():
    """Test the precise scraper"""
    scraper = PreciseInstagramScraper()
    
    try:
        await scraper.setup_browser()
        
        # Test with samantha (the source of the network capture)
        profile_data = await scraper.scrape_profile("samantharuthprabhuoffl")
        
        if profile_data:
            print(f"\n Profile Results:")
            print(f"Username: {profile_data.get('username', 'N/A')}")
            print(f"Full Name: {profile_data.get('full_name', 'N/A')}")
            print(f"Verified: {'Yes' if profile_data.get('is_verified') else 'No'}")
            print(f"Private: {'Yes' if profile_data.get('is_private') else 'No'}")
            print(f"Posts Found: {profile_data.get('posts_found', 0)}")
            
            if 'recent_posts' in profile_data:
                print(f"\n Recent Posts:")
                for i, post in enumerate(profile_data['recent_posts'][:3], 1):
                    print(f"  {i}. Likes: {post.get('like_count', 0):,} | Comments: {post.get('comment_count', 0)}")
                    print(f"     Caption: {post.get('caption', '')[:100]}...")
        
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(test_precise_scraping())