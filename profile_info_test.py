"""
Instagram Profile Information Test
This test fetches detailed profile information including follower count, bio, verification status, etc.
"""

import asyncio
import json
import urllib.parse
import zstandard as zstd
from playwright.async_api import async_playwright

async def profile_info_test():
    print("🚀 Starting Instagram Profile Info Test...")
    
    try:
        playwright = await async_playwright().start()
        
        # Launch Chrome with stealth settings
        browser = await playwright.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-first-run',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding',
                '--disable-features=TranslateUI',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor',
                '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
            ]
        )
        
        page = await browser.new_page(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        )
        
        # Navigate to Instagram
        print("🌐 Navigating to Instagram...")
        await page.goto('https://www.instagram.com/samantharuthprabhuoffl/?hl=en', wait_until='networkidle')
        
        # Wait for page to load
        await page.wait_for_timeout(3000)
        
        # Extract CSRF token from cookies
        cookies = await page.context.cookies()
        csrf_token = None
        for cookie in cookies:
            if cookie['name'] == 'csrftoken':
                csrf_token = cookie['value']
                break
        
        if not csrf_token:
            print("❌ Could not extract CSRF token")
            return
            
        print(f"✅ CSRF token extracted: {csrf_token[:20]}...")
        
        # Extract additional tokens from page
        tokens = await page.evaluate("""
            () => {
                let fb_dtsg = null;
                let lsd = null;
                
                const scripts = document.querySelectorAll('script');
                for (let script of scripts) {
                    const content = script.textContent;
                    if (content && content.includes('DTSGInitialData')) {
                        const match = content.match(/"token":"([^"]+)"/);
                        if (match) {
                            fb_dtsg = match[1];
                            break;
                        }
                    }
                }
                
                for (let script of scripts) {
                    const content = script.textContent;
                    if (content && content.includes('"LSD"')) {
                        const match = content.match(/"LSD"[^"]*"([^"]+)"/);
                        if (match) {
                            lsd = match[1];
                            break;
                        }
                    }
                }
                
                return { fb_dtsg, lsd };
            }
        """)
        
        fb_dtsg = tokens.get('fb_dtsg') or 'NAfsIaRY2KEFMsjHilUTmsmMmnkmdqnP2N-XyZZRboc5rWrFZUeQJgw:17858225011064242:1760006658'
        lsd = tokens.get('lsd') or 'Br10VT5j7HYW9lEUyWNEeg'
        
        print(f"🔑 fb_dtsg: {fb_dtsg[:30]}...")
        print(f"🔑 lsd: {lsd[:15]}...")
        
        # Make Profile Info GraphQL request with complete payload
        print("📡 Making Profile Info GraphQL request...")
        
        # Complete headers from your network capture
        headers = {
            'accept': '*/*',
            'accept-encoding': 'gzip, deflate, br, zstd',
            'accept-language': 'en-US,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'priority': 'u=1, i',
            'referer': 'https://www.instagram.com/samantharuthprabhuoffl/?hl=en',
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
            'x-csrftoken': csrf_token,
            'x-fb-friendly-name': 'PolarisProfilePageContentQuery',
            'x-fb-lsd': lsd,
            'x-ig-app-id': '936619743392459',
            'x-root-field-name': 'fetch__XDTUserDict'
        }
        
        # Complete variables from your network capture
        variables = {
            "enable_integrity_filters": True,
            "id": "4085942518",  # samantharuthprabhuoffl's user ID
            "render_surface": "PROFILE",
            "__relay_internal__pv__PolarisProjectCannesEnabledrelayprovider": True,
            "__relay_internal__pv__PolarisProjectCannesLoggedInEnabledrelayprovider": True,
            "__relay_internal__pv__PolarisCannesGuardianExperienceEnabledrelayprovider": True,
            "__relay_internal__pv__PolarisCASB976ProfileEnabledrelayprovider": False,
            "__relay_internal__pv__PolarisRepostsConsumptionEnabledrelayprovider": False
        }
        
        # Complete payload from your network capture
        payload = {
            'av': '17841477748488452',
            'hl': 'en',
            '__d': 'www',
            '__user': '0',
            '__a': '1',
            '__req': '2',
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
            'fb_dtsg': fb_dtsg,
            'jazoest': '26517',
            'lsd': lsd,
            '__spin_r': '1028820396',
            '__spin_b': 'trunk',
            '__spin_t': '1761201466',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'PolarisProfilePageContentQuery',
            'server_timestamps': 'true',
            'variables': json.dumps(variables),
            'doc_id': '24963806849976236'  # Profile info doc_id
        }
        
        # Make the request
        response = await page.request.post(
            'https://www.instagram.com/graphql/query',
            headers=headers,
            data=urllib.parse.urlencode(payload)
        )
        
        print(f"📊 Response status: {response.status}")
        
        # Handle the response - check for compression
        response_headers = response.headers
        content_encoding = response_headers.get('content-encoding', '')
        print(f"📥 Content-Encoding: {content_encoding}")
        
        # Get the raw response
        response_bytes = await response.body()
        print(f"📦 Raw response size: {len(response_bytes)} bytes")
        
        try:
            # Try to decompress if it's zstd compressed
            if 'zstd' in content_encoding:
                print("🗜️ Attempting zstd decompression...")
                dctx = zstd.ZstdDecompressor()
                decompressed = dctx.decompress(response_bytes)
                data = json.loads(decompressed.decode('utf-8'))
                print(f"✅ Decompressed size: {len(decompressed)} bytes")
            else:
                print("📄 No compression detected, parsing directly...")
                response_text = response_bytes.decode('utf-8')
                print(f"📝 Response text (first 200 chars): {response_text[:200]}")
                data = json.loads(response_text)
            
            print(f"🎯 Response keys: {list(data.keys())}")
            
            if 'data' in data and data['data'] and 'user' in data['data']:
                user = data['data']['user']
                print(f"\n✅ Profile Information Retrieved:")
                print(f"👤 Username: {user.get('username', 'Unknown')}")
                print(f"📝 Full Name: {user.get('full_name', 'Unknown')}")
                print(f"✅ Verified: {user.get('is_verified', False)}")
                print(f"🔒 Private: {user.get('is_private', False)}")
                print(f"👥 Followers: {user.get('follower_count', 0):,}")
                print(f"👤 Following: {user.get('following_count', 0):,}")
                print(f"📸 Posts: {user.get('media_count', 0):,}")
                print(f"🎬 Clips: {user.get('total_clips_count', 0):,}")
                print(f"📖 Bio: {user.get('biography', 'No bio')}")
                print(f"🌐 External URL: {user.get('external_url', 'None')}")
                print(f"🏢 Business Account: {user.get('is_business', False)}")
                print(f"🎭 Account Type: {user.get('account_type', 'Unknown')}")
                
                # Bio links
                bio_links = user.get('bio_links', [])
                if bio_links:
                    print(f"\n🔗 Bio Links ({len(bio_links)}):")
                    for i, link in enumerate(bio_links, 1):
                        print(f"  {i}. {link.get('title', 'Untitled')}: {link.get('url', 'No URL')}")
                
                # Profile picture
                profile_pic = user.get('profile_pic_url', '')
                hd_profile_pic = user.get('hd_profile_pic_url_info', {}).get('url', '')
                if hd_profile_pic:
                    print(f"🖼️ HD Profile Picture: {hd_profile_pic[:80]}...")
                elif profile_pic:
                    print(f"🖼️ Profile Picture: {profile_pic[:80]}...")
                
                print(f"\n🎉 SUCCESS! Complete profile data retrieved for {user.get('username')}")
                
            else:
                print("❌ No user data in response")
                if 'errors' in data:
                    print(f"❌ Errors: {data['errors']}")
                    
        except Exception as e:
            print(f"❌ Error parsing response: {e}")
            print(f"📄 Raw response (first 500 chars): {response_bytes[:500]}")
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
    
    finally:
        print("🔄 Closing browser...")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(profile_info_test())