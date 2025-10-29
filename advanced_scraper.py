import asyncio
import json
import random
import time
import urllib.parse
import zstandard as zstd
from typing import Dict, List, Optional, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from scraping_config import ScrapingConfig, ProxyManager, RateLimiter, get_browser_headers, get_graphql_headers, get_instagram_payload_params

class AdvancedInstagramScraper:
    """Advanced Instagram scraper with anti-detection measures"""
    
    def __init__(self, app_id: str, doc_ids: dict, proxy_pool: List[str] = None):
        self.config = ScrapingConfig()
        self.config.INSTAGRAM_APP_ID = app_id
        self.config.INSTAGRAM_DOC_IDS = doc_ids
        
        self.proxy_manager = ProxyManager(proxy_pool or [])
        self.rate_limiter = RateLimiter(self.config.RATE_LIMITS)
        
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
        self.csrf_token = ""
        self.fb_dtsg = ""
        self.lsd_token = ""
        self.session_cookies = {}
        
    async def setup_browser(self):
        """Initialize browser with anti-detection measures"""
        playwright = await async_playwright().start()
        
        # Random browser type selection
        browser_types = ['chrome_latest', 'firefox_latest']
        selected_browser = random.choice(browser_types)
        print(f" Using browser profile: {selected_browser}")
        
        # Get current proxy
        current_proxy = self.proxy_manager.get_next_proxy()
        
        # Browser launch options with stealth
        launch_options = {
            'headless': True,  # Set to False for debugging
            'args': [
                '--disable-blink-features=AutomationControlled',
                '--disable-features=VizDisplayCompositor',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=site-per-process',
                '--flag-switches-begin',
                '--disable-extensions-except=/path/to/extension',
                '--disable-extensions',
                '--flag-switches-end'
            ]
        }
        
        # Add proxy if available
        if current_proxy:
            proxy_config = {
                'server': current_proxy.split('@')[1] if '@' in current_proxy else current_proxy,
                'username': current_proxy.split('://')[1].split(':')[0] if '@' in current_proxy else None,
                'password': current_proxy.split(':')[2].split('@')[0] if '@' in current_proxy else None,
            }
            launch_options['proxy'] = proxy_config
            print(f" Using proxy: {proxy_config['server']}")
        
        # Launch browser
        if 'chrome' in selected_browser:
            self.browser = await playwright.chromium.launch(**launch_options)
        else:
            self.browser = await playwright.firefox.launch(**launch_options)
        
        # Create context with fingerprinting
        context_options = {
            'viewport': {'width': 1920, 'height': 1080},
            'user_agent': self.config.BROWSER_FINGERPRINTS[selected_browser]['user_agent'],
            'locale': 'en-US',
            'timezone_id': 'America/New_York',
        }
        
        self.context = await self.browser.new_context(**context_options)
        
        # Add stealth modifications
        await self.context.add_init_script("""
            // Remove webdriver property
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            // Mock chrome runtime
            window.chrome = {
                runtime: {},
            };
            
            // Mock permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Cypress.env('notification_permission') || 'granted' }) :
                    originalQuery(parameters)
            );
        """)
        
        self.page = await self.context.new_page()
        
        # Set extra headers
        headers = get_browser_headers(selected_browser)
        await self.page.set_extra_http_headers(headers)
        
    async def human_like_delay(self, action_type: str = 'general'):
        """Add human-like delays between actions"""
        if action_type == 'scroll':
            delay = random.choice(self.config.HUMAN_BEHAVIOR['scroll_delays'])
        elif action_type == 'click':
            delay = random.choice(self.config.HUMAN_BEHAVIOR['click_delays'])
        else:
            delay = random.uniform(0.5, 2.0)
        
        await asyncio.sleep(delay)
    
    async def simulate_human_behavior(self):
        """Simulate human-like mouse movements and scrolling"""
        if not self.config.HUMAN_BEHAVIOR['mouse_movements']:
            return
            
        # Random mouse movement
        await self.page.mouse.move(
            random.randint(100, 800),
            random.randint(100, 600)
        )
        
        # Random scroll
        scroll_amount = random.randint(-200, 200)
        await self.page.mouse.wheel(0, scroll_amount)
        await self.human_like_delay('scroll')
    
    async def get_csrf_token(self) -> str:
        """Extract CSRF token and other required tokens from Instagram page"""
        try:
            # Navigate to Instagram homepage
            await self.page.goto(self.config.INSTAGRAM_BASE_URL, wait_until='networkidle')
            await self.human_like_delay()
            
            # Extract CSRF token from cookies
            cookies = await self.context.cookies()
            for cookie in cookies:
                if cookie['name'] == 'csrftoken':
                    self.csrf_token = cookie['value']
                    print(f" CSRF token obtained: {self.csrf_token[:10]}...")
                    break
            
            # Extract fb_dtsg and lsd from page content
            page_content = await self.page.content()
            
            # Look for fb_dtsg in script tags
            fb_dtsg_match = await self.page.evaluate("""
                () => {
                    const scripts = document.querySelectorAll('script');
                    for (let script of scripts) {
                        const content = script.textContent;
                        if (content && content.includes('DTSGInitialData')) {
                            const match = content.match(/"token":"([^"]+)"/);
                            if (match) return match[1];
                        }
                    }
                    return null;
                }
            """)
            
            if fb_dtsg_match:
                self.fb_dtsg = fb_dtsg_match
                print(f" fb_dtsg obtained: {self.fb_dtsg[:10]}...")
            
            # Look for lsd token 
            lsd_match = await self.page.evaluate("""
                () => {
                    const scripts = document.querySelectorAll('script');
                    for (let script of scripts) {
                        const content = script.textContent;
                        if (content && content.includes('"LSD"')) {
                            const match = content.match(/"LSD"[^"]*"([^"]+)"/);
                            if (match) return match[1];
                        }
                    }
                    return null;
                }
            """)
            
            if lsd_match:
                self.lsd_token = lsd_match
                print(f" LSD token obtained: {self.lsd_token[:10]}...")
            
            # Fallback: try to find in page content with regex
            if not self.csrf_token:
                csrf_meta = await self.page.query_selector('meta[name="csrf-token"]')
                if csrf_meta:
                    self.csrf_token = await csrf_meta.get_attribute('content')
            
            if self.csrf_token:
                return self.csrf_token
            else:
                print(" Could not find CSRF token")
                return ""
            
        except Exception as e:
            print(f" Error getting tokens: {e}")
            return ""
    
    async def make_graphql_request(self, username: str, doc_id: str) -> dict:
        """Make GraphQL request to Instagram with exact browser patterns from network capture"""
        try:
            # Apply rate limiting first
            await self.human_like_delay()
            
            # Get all required tokens first
            if not self.csrf_token:
                await self.get_csrf_token()
            
            # Use exact headers from your network capture
            headers = {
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
                'x-csrftoken': self.csrf_token or 'X1FsTvxBsnKoHJHttOpjIsTesPFpMy5H',
                'x-fb-friendly-name': 'PolarisProfilePostsQuery',
                'x-fb-lsd': self.lsd_token or 'Br10VT5j7HYW9lEUyWNEeg',
                'x-ig-app-id': '936619743392459',
                'x-root-field-name': 'xdt_api__v1__feed__user_timeline_graphql_connection'
            }
            
            # Build exact variables from your network capture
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
            
            # Build exact payload as shown in network capture
            payload_data = {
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
                'fb_dtsg': self.fb_dtsg or 'NAfsIaRY2KEFMsjHilUTmsmMmnkmdqnP2N-XyZZRboc5rWrFZUeQJgw:17858225011064242:1760006658',
                'jazoest': '26517',
                'lsd': self.lsd_token or 'Br10VT5j7HYW9lEUyWNEeg',
                '__spin_r': '1028820396',
                '__spin_b': 'trunk',
                '__spin_t': '1761201466',
                'fb_api_caller_class': 'RelayModern',
                'fb_api_req_friendly_name': 'PolarisProfilePostsQuery',
                'server_timestamps': 'true',
                'variables': json.dumps(variables),
                'doc_id': doc_id
            }
            
            print(f"📡 Making precise GraphQL request for @{username} (doc_id: {doc_id})")
            
            # Add human behavior before request
            await self.simulate_human_behavior()
            
            # Make the request using Playwright's fetch with exact structure
            response = await self.page.request.post(
                self.config.INSTAGRAM_GRAPHQL_URL,
                headers=headers,
                data=urllib.parse.urlencode(payload_data)
            )
            
            if response.ok:
                # Handle zstd compression from Instagram
                content_encoding = response.headers.get('content-encoding', '').lower()
                
                if content_encoding == 'zstd':
                    print("🗜️ Decompressing zstd response...")
                    response_body = await response.body()
                    dctx = zstd.ZstdDecompressor()
                    decompressed = dctx.decompress(response_body)
                    response_text = decompressed.decode('utf-8')
                    data = json.loads(response_text)
                else:
                    data = await response.json()
                
                # Check for expected structure from your network capture
                if 'data' in data and 'xdt_api__v1__feed__user_timeline_graphql_connection' in data['data']:
                    timeline_data = data['data']['xdt_api__v1__feed__user_timeline_graphql_connection']
                    print(f" SUCCESS! Got timeline data with {len(timeline_data.get('edges', []))} posts")
                    return data
                elif 'errors' in data:
                    print(f" GraphQL errors: {data['errors']}")
                    return data
                else:
                    print(f" GraphQL request successful for {username} (different structure)")
                    return data
            else:
                error_text = await response.text()
                print(f" GraphQL request failed: {response.status} - {error_text[:200]}...")
                return {}
                
        except Exception as e:
            print(f" Error making GraphQL request: {e}")
            return {}

    async def scrape_profile_fallback(self, username: str) -> Optional[Dict[str, Any]]:
        """Fallback method using page scraping"""
        try:
            profile_url = f"{self.config.INSTAGRAM_BASE_URL}/{username}/"
            print(f" Fallback: Scraping profile page for @{username}")
            
            await self.page.goto(profile_url, wait_until='networkidle')
            await self.human_like_delay()
            await self.simulate_human_behavior()
            
            # Wait for profile data to load
            await self.page.wait_for_selector('[data-testid="user-avatar"]', timeout=10000)
            
            # Extract profile data from page
            profile_data = await self.page.evaluate("""
                () => {
                    // Try to find profile data in various script tags
                    const scripts = document.querySelectorAll('script');
                    for (let script of scripts) {
                        const content = script.textContent;
                        if (content && content.includes('ProfilePage')) {
                            try {
                                // Try different patterns for data extraction
                                let match = content.match(/"ProfilePage":\[({.+?})\]/);
                                if (match) {
                                    return JSON.parse(match[1]);
                                }
                            } catch (e) {
                                continue;
                            }
                        }
                    }
                    
                    // Fallback: extract visible data
                    const username = document.querySelector('h2')?.textContent || '';
                    const bio = document.querySelector('div.-vDIg span')?.textContent || '';
                    
                    return {
                        username: username,
                        biography: bio,
                        edge_followed_by: { count: 0 },
                        edge_follow: { count: 0 },
                        edge_owner_to_timeline_media: { count: 0, edges: [] }
                    };
                }
            """)
            
            return profile_data
            
        except Exception as e:
            print(f" Error in fallback scraping: {e}")
            return None
    
    async def extract_profile_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and format profile data"""
        try:
            # Handle different GraphQL response structures
            if 'data' in raw_data and 'user' in raw_data['data']:
                user_data = raw_data['data']['user']
            elif 'graphql' in raw_data and 'user' in raw_data['graphql']:
                user_data = raw_data['graphql']['user']
            else:
                user_data = raw_data
            
            # Extract profile information
            profile = {
                "username": user_data.get("username", "N/A"),
                "full_name": user_data.get("full_name", "N/A"),
                "biography": user_data.get("biography", ""),
                "followers_count": user_data.get("edge_followed_by", {}).get("count", 0),
                "following_count": user_data.get("edge_follow", {}).get("count", 0),
                "posts_count": user_data.get("edge_owner_to_timeline_media", {}).get("count", 0),
                "profile_pic_url": user_data.get("profile_pic_url_hd", ""),
                "is_private": user_data.get("is_private", False),
                "is_verified": user_data.get("is_verified", False),
                "recent_media": []
            }
            
            # Extract recent media
            media_edges = user_data.get("edge_owner_to_timeline_media", {}).get("edges", [])
            for edge in media_edges[:12]:  # Limit to 12 recent posts
                node = edge.get("node", {})
                
                caption = ""
                caption_edges = node.get("edge_media_to_caption", {}).get("edges", [])
                if caption_edges:
                    caption = caption_edges[0].get("node", {}).get("text", "")
                
                media_item = {
                    "id": node.get("id", ""),
                    "shortcode": node.get("shortcode", ""),
                    "display_url": node.get("display_url", ""),
                    "is_video": node.get("is_video", False),
                    "caption": caption,
                    "like_count": node.get("edge_liked_by", {}).get("count", 0),
                    "comment_count": node.get("edge_media_to_comment", {}).get("count", 0),
                    "taken_at_timestamp": node.get("taken_at_timestamp", 0),
                    "dimensions": node.get("dimensions", {}),
                }
                
                profile["recent_media"].append(media_item)
            
            return profile
            
        except Exception as e:
            print(f" Error extracting profile data: {e}")
            return {}
    
    async def scrape_user_comprehensive(self, username: str) -> Optional[Dict[str, Any]]:
        """Comprehensive user scraping using multiple GraphQL endpoints"""
        try:
            print(f" Starting comprehensive scrape for @{username}")
            
            # Setup browser if not already done
            if not self.browser:
                await self.setup_browser()
            
            # Get CSRF token
            if not self.csrf_token:
                await self.get_csrf_token()
            
            # Initialize result structure
            comprehensive_data = {
                "username": username,
                "profile_data": {},
                "media_data": {},
                "raw_responses": {}
            }
            
            # Try different GraphQL queries with your specific doc_ids
            query_attempts = [
                {
                    'type': 'user_timeline',
                    'variables': {'id': username, 'first': 12},  # Timeline requires user ID, will try username first
                    'description': 'User timeline/media feed'
                },
                {
                    'type': 'user_timeline_alt',
                    'variables': {'username': username, 'first': 12},
                    'description': 'Alternative timeline endpoint'
                },
                {
                    'type': 'user_discovery',
                    'variables': {'target_id': username},
                    'description': 'User discovery/suggestions'
                }
            ]
            
            # Try each query type
            for attempt in query_attempts:
                if attempt['type'] in self.config.INSTAGRAM_DOC_IDS and self.config.INSTAGRAM_DOC_IDS[attempt['type']]:
                    print(f" Trying {attempt['description']}...")
                    
                    data = await self.make_graphql_request(attempt['type'], attempt['variables'])
                    if data:
                        comprehensive_data['raw_responses'][attempt['type']] = data
                        print(f" Got {attempt['description']}")
                    else:
                        print(f" Failed to get {attempt['description']}")
                else:
                    print(f" Skipping {attempt['description']} - no doc_id configured")
            
            # If GraphQL failed, try fallback
            if not comprehensive_data['raw_responses']:
                print(" All GraphQL attempts failed, trying fallback method...")
                fallback_data = await self.scrape_profile_fallback(username)
                if fallback_data:
                    comprehensive_data['raw_responses']['fallback'] = fallback_data
            
            # Extract and combine data from all successful responses
            if comprehensive_data['raw_responses']:
                profile_data = await self.extract_comprehensive_profile_data(comprehensive_data['raw_responses'])
                comprehensive_data['profile_data'] = profile_data
                
                print(f" Successfully scraped @{username}")
                return comprehensive_data
            else:
                print(f" Could not scrape any data for @{username}")
                return None
                
        except Exception as e:
            print(f" Error in comprehensive scrape for @{username}: {e}")
            return None
    
    async def extract_comprehensive_profile_data(self, raw_responses: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and combine profile data from multiple GraphQL responses"""
        try:
            profile = {
                "username": "N/A",
                "full_name": "N/A", 
                "biography": "",
                "followers_count": 0,
                "following_count": 0,
                "posts_count": 0,
                "profile_pic_url": "",
                "is_private": False,
                "is_verified": False,
                "recent_media": [],
                "extraction_source": []
            }
            
            # Process each response type
            for response_type, data in raw_responses.items():
                profile["extraction_source"].append(response_type)
                
                try:
                    # Handle Instagram's new API structure
                    if 'data' in data:
                        # Handle user timeline feed response
                        if 'xdt_api__v1__feed__user_timeline_graphql_connection' in data['data']:
                            timeline_data = data['data']['xdt_api__v1__feed__user_timeline_graphql_connection']
                            edges = timeline_data.get('edges', [])
                            
                            # Extract user info from first post if available
                            if edges:
                                first_post = edges[0].get('node', {})
                                user_info = first_post.get('user') or first_post.get('owner', {})
                                
                                if user_info:
                                    profile.update({
                                        "username": user_info.get("username", profile["username"]),
                                        "full_name": user_info.get("full_name", profile["full_name"]),
                                        "is_verified": user_info.get("is_verified", profile["is_verified"]),
                                        "is_private": user_info.get("is_private", profile["is_private"]),
                                    })
                                    
                                    # Profile pic URL
                                    if user_info.get("hd_profile_pic_url_info", {}).get("url"):
                                        profile["profile_pic_url"] = user_info["hd_profile_pic_url_info"]["url"]
                                    elif user_info.get("profile_pic_url"):
                                        profile["profile_pic_url"] = user_info["profile_pic_url"]
                            
                            # Extract media posts
                            for edge in edges[:12]:  # Limit to 12 posts
                                node = edge.get('node', {})
                                
                                # Extract caption
                                caption = ""
                                if node.get('caption', {}) and node['caption'].get('text'):
                                    caption = node['caption']['text']
                                
                                # Handle carousel media (multiple images/videos)
                                media_items = []
                                if node.get('carousel_media'):
                                    for carousel_item in node['carousel_media'][:5]:  # First 5 items
                                        if carousel_item.get('image_versions2', {}).get('candidates'):
                                            media_items.append({
                                                "url": carousel_item['image_versions2']['candidates'][0]['url'],
                                                "type": "carousel_item",
                                                "width": carousel_item['image_versions2']['candidates'][0].get('width', 0),
                                                "height": carousel_item['image_versions2']['candidates'][0].get('height', 0)
                                            })
                                else:
                                    # Single image/video
                                    if node.get('image_versions2', {}).get('candidates'):
                                        media_items.append({
                                            "url": node['image_versions2']['candidates'][0]['url'],
                                            "type": "single_media",
                                            "width": node['image_versions2']['candidates'][0].get('width', 0),
                                            "height": node['image_versions2']['candidates'][0].get('height', 0)
                                        })
                                
                                post_data = {
                                    "id": node.get("id", ""),
                                    "pk": node.get("pk", ""),
                                    "code": node.get("code", ""),
                                    "caption": caption,
                                    "like_count": node.get("like_count", 0),
                                    "comment_count": node.get("comment_count", 0),
                                    "taken_at": node.get("taken_at", 0),
                                    "media_type": node.get("media_type", 0),
                                    "product_type": node.get("product_type", ""),
                                    "is_video": bool(node.get("video_versions")),
                                    "carousel_media_count": node.get("carousel_media_count", 0),
                                    "media_items": media_items,
                                    "original_width": node.get("original_width", 0),
                                    "original_height": node.get("original_height", 0),
                                }
                                
                                # Avoid duplicates
                                if not any(m.get("id") == post_data["id"] for m in profile["recent_media"]):
                                    profile["recent_media"].append(post_data)
                        
                        # Handle discovery/chaining response  
                        elif 'xdt_api__v1__discover__chaining' in data['data']:
                            # This contains suggested users, not much profile data
                            pass
                        
                        # Handle traditional GraphQL structure
                        elif 'user' in data['data']:
                            user_data = data['data']['user']
                            profile.update({
                                k: user_data.get(k, profile[k]) for k in [
                                    "username", "full_name", "biography", "is_private", "is_verified"
                                ] if user_data.get(k) not in [None, ""]
                            })
                            
                            # Update counts
                            for count_field, data_path in [
                                ("followers_count", "edge_followed_by.count"),
                                ("following_count", "edge_follow.count"), 
                                ("posts_count", "edge_owner_to_timeline_media.count")
                            ]:
                                try:
                                    keys = data_path.split('.')
                                    value = user_data
                                    for key in keys:
                                        value = value[key]
                                    if value > profile[count_field]:
                                        profile[count_field] = value
                                except (KeyError, TypeError):
                                    pass
                    
                    # Handle fallback data structure
                    elif isinstance(data, dict) and 'username' in data:
                        user_data = data
                        profile.update({
                            k: user_data.get(k, profile[k]) for k in [
                                "username", "full_name", "biography", "is_private", "is_verified"
                            ] if user_data.get(k) not in [None, ""]
                        })
                
                except Exception as e:
                    print(f" Error processing {response_type} response: {e}")
                    continue
            
            # Set posts count from actual media count if not set
            if profile["posts_count"] == 0 and profile["recent_media"]:
                profile["posts_count"] = len(profile["recent_media"])
            
            return profile
            
        except Exception as e:
            print(f" Error extracting comprehensive profile data: {e}")
            return {}
    
    async def scrape_profile(self, username: str) -> Dict[str, Any]:
        """Main method to scrape Instagram profile using GraphQL API"""
        try:
            print(f" Starting profile scrape for @{username}")
            
            # Apply rate limiting
            await self.human_like_delay()
            
            # Try GraphQL approach first
            for doc_name, doc_id in self.config.INSTAGRAM_DOC_IDS.items():
                print(f" Trying GraphQL with {doc_name} (doc_id: {doc_id})")
                
                graphql_data = await self.make_graphql_request(username, doc_id)
                
                if graphql_data:
                    # Extract comprehensive profile data
                    profile_data = await self.extract_comprehensive_profile_data([
                        ("graphql", graphql_data)
                    ])
                    
                    if profile_data and profile_data.get("username"):
                        print(f" Successfully scraped @{username} using {doc_name}")
                        return profile_data
                    else:
                        print(f" No valid data from {doc_name}, trying next...")
                        continue
                else:
                    print(f" Failed to get data from {doc_name}")
                    continue
            
            # If GraphQL fails, try fallback page scraping
            print(f" GraphQL failed, trying fallback page scraping for @{username}")
            fallback_data = await self.scrape_profile_fallback(username)
            
            if fallback_data:
                profile_data = await self.extract_comprehensive_profile_data([
                    ("fallback", fallback_data)
                ])
                
                if profile_data and profile_data.get("username"):
                    print(f" Successfully scraped @{username} using fallback method")
                    return profile_data
            
            # If everything fails
            print(f" All scraping methods failed for @{username}")
            return {
                "username": username,
                "error": "Failed to scrape profile",
                "full_name": "N/A",
                "biography": "",
                "followers_count": 0,
                "following_count": 0,
                "posts_count": 0,
                "recent_media": []
            }
            
        except Exception as e:
            print(f" Error scraping profile {username}: {e}")
            return {
                "username": username,
                "error": str(e),
                "full_name": "N/A",
                "biography": "",
                "followers_count": 0,
                "following_count": 0,
                "posts_count": 0,
                "recent_media": []
            }

    async def close(self):
        """Close browser and cleanup"""
        if self.browser:
            await self.browser.close()
            print(" Browser closed")

# Async context manager for easy usage
class InstagramScraperContext:
    def __init__(self, app_id: str, doc_ids: dict, proxy_pool: List[str] = None):
        self.scraper = AdvancedInstagramScraper(app_id, doc_ids, proxy_pool)
    
    async def __aenter__(self):
        return self.scraper
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.scraper.close()