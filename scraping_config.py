# Advanced Instagram Scraper Configuration
import random
import time
from typing import List, Dict, Any

class ScrapingConfig:
    """Configuration for advanced Instagram scraping with anti-detection"""
    
    # Residential proxy pool configuration
    PROXY_POOL = [
        # Add your residential proxy endpoints here
        # Format: "http://username:password@proxy-server:port"
        # Example: "http://user123:pass456@residential-proxy1.com:8080"
    ]
    
    # Instagram GraphQL endpoints and IDs
    INSTAGRAM_APP_ID = "936619743392459"  # Your Instagram App ID
    
    # Multiple Doc IDs for different query types
    INSTAGRAM_DOC_IDS = {
        'user_timeline': '31850238601258116',    # User timeline/posts (updated)
        'user_discovery': '9884838111608092',    # Discovery chaining
        'user_profile': '',     # Profile info (bio, counts, etc.)
        'user_media': '',       # User's posts/media
        'post_details': '',     # Individual post details
        'user_followers': '',   # Followers list
        'user_following': '',   # Following list
        'user_stories': '',     # User stories
    }
    
    # Base URLs
    INSTAGRAM_BASE_URL = "https://www.instagram.com"
    INSTAGRAM_GRAPHQL_URL = "https://www.instagram.com/graphql/query/"
    
    # Browser fingerprints for TLS rotation
    BROWSER_FINGERPRINTS = {
        'chrome_latest': {
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'sec_ch_ua': '"Google Chrome";v="119", "Chromium";v="119", "Not?A_Brand";v="24"',
            'sec_ch_ua_platform': '"Windows"',
            'sec_ch_ua_mobile': '?0',
        },
        'firefox_latest': {
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0',
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'accept_language': 'en-US,en;q=0.5',
        },
        'chrome_mobile': {
            'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/119.0.6045.109 Mobile/15E148 Safari/604.1',
            'sec_ch_ua': '"Google Chrome";v="119", "Chromium";v="119", "Not?A_Brand";v="24"',
            'sec_ch_ua_mobile': '?1',
            'sec_ch_ua_platform': '"iOS"',
        }
    }
    
    # Correct header order for different browsers
    CHROME_HEADER_ORDER = [
        'sec-ch-ua',
        'sec-ch-ua-mobile',
        'sec-ch-ua-platform',
        'upgrade-insecure-requests',
        'user-agent',
        'accept',
        'sec-fetch-site',
        'sec-fetch-mode',
        'sec-fetch-user',
        'sec-fetch-dest',
        'accept-encoding',
        'accept-language',
        'cookie'
    ]
    
    FIREFOX_HEADER_ORDER = [
        'user-agent',
        'accept',
        'accept-language',
        'accept-encoding',
        'upgrade-insecure-requests',
        'sec-fetch-dest',
        'sec-fetch-mode',
        'sec-fetch-site',
        'cookie'
    ]
    
    # Rate limiting configuration
    RATE_LIMITS = {
        'min_delay': 2.0,      # Minimum delay between requests (seconds)
        'max_delay': 8.0,      # Maximum delay between requests
        'burst_limit': 3,      # Max requests before longer pause
        'burst_cooldown': 30,  # Cooldown after burst (seconds)
        'proxy_rotation_freq': 5,  # Rotate proxy every N requests
    }
    
    # Human-like behavior patterns
    HUMAN_BEHAVIOR = {
        'scroll_delays': [0.5, 1.2, 2.1, 0.8, 1.5],  # Random scroll timing
        'click_delays': [0.3, 0.7, 1.1, 0.5, 0.9],   # Random click timing
        'typing_speed': (0.05, 0.3),  # Min/max delay between keystrokes
        'mouse_movements': True,       # Add random mouse movements
    }

class ProxyManager:
    """Manages residential proxy rotation"""
    
    def __init__(self, proxy_pool: List[str]):
        self.proxy_pool = proxy_pool
        self.current_index = 0
        self.request_count = 0
        
    def get_next_proxy(self) -> str:
        """Get next proxy in rotation"""
        if not self.proxy_pool:
            return None
            
        proxy = self.proxy_pool[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.proxy_pool)
        return proxy
    
    def should_rotate(self, rotation_freq: int) -> bool:
        """Check if proxy should be rotated"""
        self.request_count += 1
        return self.request_count % rotation_freq == 0

class RateLimiter:
    """Manages request rate limiting with human-like patterns"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.request_count = 0
        self.last_request_time = 0
        
    def wait_if_needed(self):
        """Apply rate limiting with random delays"""
        current_time = time.time()
        
        # Calculate delay
        if self.request_count > 0:
            time_since_last = current_time - self.last_request_time
            min_delay = self.config['min_delay']
            max_delay = self.config['max_delay']
            
            # Random delay between min and max
            required_delay = random.uniform(min_delay, max_delay)
            
            # Burst protection
            if self.request_count % self.config['burst_limit'] == 0:
                required_delay += self.config['burst_cooldown']
                print(f"🛑 Burst limit reached, cooling down for {required_delay:.1f}s")
            
            if time_since_last < required_delay:
                sleep_time = required_delay - time_since_last
                print(f"⏳ Rate limiting: waiting {sleep_time:.1f}s")
                time.sleep(sleep_time)
        
        self.request_count += 1
        self.last_request_time = time.time()

def get_browser_headers(browser_type: str = 'chrome_latest') -> Dict[str, str]:
    """Get properly ordered headers for browser mimicry"""
    config = ScrapingConfig()
    fingerprint = config.BROWSER_FINGERPRINTS.get(browser_type, config.BROWSER_FINGERPRINTS['chrome_latest'])
    
    base_headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-encoding': 'gzip, deflate, br',
        'accept-language': 'en-US,en;q=0.9',
        'cache-control': 'max-age=0',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'none',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
    }
    
    # Merge with browser-specific headers
    headers = {**base_headers, **fingerprint}
    
    return headers

def get_graphql_headers(browser_type: str = 'chrome_latest') -> Dict[str, str]:
    """Get headers specifically for GraphQL requests matching Instagram's exact order"""
    
    # Instagram's exact header order from your network capture
    headers = {
        'accept': '*/*',
        'accept-encoding': 'gzip, deflate, br, zstd',
        'accept-language': 'en-US,en;q=0.9',
        'content-type': 'application/x-www-form-urlencoded',
        'origin': 'https://www.instagram.com',
        'priority': 'u=1, i',
        'referer': 'https://www.instagram.com/',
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
        'x-csrftoken': '',  # Will be set dynamically
        'x-fb-friendly-name': 'PolarisProfilePostsQuery',
        'x-fb-lsd': '',  # Will be set dynamically
        'x-ig-app-id': ScrapingConfig.INSTAGRAM_APP_ID,
        'x-root-field-name': 'xdt_api__v1__feed__user_timeline_graphql_connection',
    }
    
    return headers

def get_instagram_payload_params() -> Dict[str, str]:
    """Get Instagram's standard payload parameters"""
    return {
        'av': '17841477748488452',
        'hl': 'en',
        '__d': 'www',
        '__user': '0',
        '__a': '1',
        '__req': '6',
        '__hs': '20382.HYP:instagram_web_pkg.2.1...0',
        'dpr': '1',
        '__ccg': 'EXCELLENT',
        '__rev': '1028698734',
        '__s': 'vwtnlc:93271y:qouea5',
        '__hsi': '7563586525949236171',
        '__dyn': '7xe5WwlEnwn8K2Wmh0no6u5U4e1ZyUW3qi2K360O82Zwa24o0B-q1ew6ywaq0yE462m0nS4oaEd86a3a1YwBgao1aU2swbOU2zxe2GewGw9a361qw8W5U4q3y0vC2-azo7u3u2C2O0Lo6-3u2WE5B0bK1Iwqo5p0qZ6goK10K5V8aUuwm8jxK2K0P8KmUhw4rwhEcE4e1bzomw',
        '__csr': 'hY2REt7Mhl9ibPO8W9OJJSCyr_6dAv9q_ThagCpu9Z26FbGyACFi2KdQq9KnhAyFKENsxJ1jjCGZGV-uu_BVF46eh6hbBFlABpolUHgKnDgqBm6GUCFV9e9zFGQqlDyFLDykjCyGF4VuJei2C6Fp4ujKiXgG9AAwCgCcXAJ1toF4CgK6k27K58J7yoC7EKaxyfBDwfeE01naU3JKcUfEiK3m0iSu0Qj0xK05e8daH9zXm-0NEzwkU0k7U0Rkw0Eu5E-ukAwaFEap61exeEjg982twlK0qu1Ywmi5o1g9Ux2VU29waAx8x2VU118258i8gKq1oxrw3tcYgEjiDy0Im48881ME05y205rU2Sw0xYw1N648',
        '__hsdp': 'l0VhQdwxk5lish3S8IdNb-IxqMh7RxsFbqmhczqqiNKaqzoKaJ14q4QbyoAg0CVUjwmSrwt8hxq4EhyKuS4k55yol8fU98oje0y82hwCwGgpwiV82vzHwi8lgcE7C6olK9K7oy7Vlxm3mm7EWawko2Rw4WzE3Xwde4EcUbK3m0FGw6uwuE7-8wdW0CU2bw8e0jO0D8bo1rF4Egwho2qwDwfm',
        '__hblp': '0cm3-18xy9wso4W3a5o2QwjoaCq3C7olyonCzp8hy49gS23yu4Ug-26EC0wVEnwioC8wQxO9wGgOcwGA-5QU2vCDFa5EDxF6KbBgW6VU885ei6olKdxS2y8xm3aFouzEGEe8lwMw8i5o3ewjpUW1nw9G8wqUfoaoiwPwKUS2u0FGwfTw9W3219DwtQu2u1Nwh82rw8K0wU5i0VQ1nwgUbobEb8f83lWl3KbwVxm3i3C542u6o2hxu4888',
        '__sjsp': 'l488NjRWQ9hl10qA1dh94qCnqVVTJrmlCg-7voGdOnFtbqa8RxK49oObzUFx2bzA5cJ01Hy',
        '__comet_req': '7',
        'jazoest': '26505',
        '__spin_r': '1028698734',
        '__spin_b': 'trunk',
        '__spin_t': '1761034719',
        'fb_api_caller_class': 'RelayModern',
        'fb_api_req_friendly_name': 'PolarisProfilePostsQuery',
        'server_timestamps': 'true',
    }