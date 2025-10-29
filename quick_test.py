#!/usr/bin/env python3
"""
Simple test for the updated advanced scraper using Chrome
"""

import asyncio
from playwright.async_api import async_playwright

async def chrome_test():
    """Test with direct Chrome setup"""
    
    print("🚀 Chrome Test - Direct Browser Setup")
    print("=" * 50)
    
    playwright = await async_playwright().start()
    
    try:
        # Launch Chrome with specific args
        print("🌐 Launching Chrome...")
        browser = await playwright.chromium.launch(
            headless=False,  # Show browser
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-web-security'
            ]
        )
        
        # Create context
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        )
        
        page = await context.new_page()
        
        print("📱 Navigating to Instagram...")
        await page.goto('https://www.instagram.com/', wait_until='networkidle')
        await asyncio.sleep(2)
        
        print("🔑 Extracting tokens...")
        
        # Get CSRF token
        cookies = await context.cookies()
        csrf_token = None
        for cookie in cookies:
            if cookie['name'] == 'csrftoken':
                csrf_token = cookie['value']
                print(f"✅ CSRF: {csrf_token[:10]}...")
                break
        
        if not csrf_token:
            print("❌ No CSRF token found")
            return
        
        # Make a GraphQL request with complete payload
        print("📡 Making GraphQL request with full payload...")
        
        import json
        import urllib.parse
        import zstandard as zstd
        
        # Extract additional tokens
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
        
        fb_dtsg = tokens.get('fb_dtsg') or 'fallback_dtsg'
        lsd = tokens.get('lsd') or 'fallback_lsd'
        
        print(f"🔑 fb_dtsg: {fb_dtsg[:20]}...")
        print(f"🔑 lsd: {lsd[:10]}...")
        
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
            'x-fb-friendly-name': 'PolarisProfilePostsQuery',
            'x-fb-lsd': lsd,
            'x-ig-app-id': '936619743392459',
            'x-root-field-name': 'xdt_api__v1__feed__user_timeline_graphql_connection'
        }
        
        # Complete variables from your network capture
        variables = {
            "data": {
                "count": 12,
                "include_reel_media_seen_timestamp": True,
                "include_relationship_info": True,
                "latest_besties_reel_media": True,
                "latest_reel_media": True
            },
            "username": "samantharuthprabhuoffl",
            "__relay_internal__pv__PolarisIsLoggedInrelayprovider": True
        }
        
        # Complete payload from your network capture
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
            'fb_dtsg': fb_dtsg,
            'jazoest': '26517',
            'lsd': lsd,
            '__spin_r': '1028820396',
            '__spin_b': 'trunk',
            '__spin_t': '1761201466',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'PolarisProfilePostsQuery',
            'server_timestamps': 'true',
            'variables': json.dumps(variables),
            'doc_id': '31850238601258116'
        }
        
        response = await page.request.post(
            'https://www.instagram.com/graphql/query',
            headers=headers,
            data=urllib.parse.urlencode(payload)
        )
        
        print(f"📊 Response Status: {response.status}")
        
        if response.status == 200:
            try:
                content_encoding = response.headers.get('content-encoding', '') or ''
                content_encoding = content_encoding.lower()
                
                print(f"📋 Content-Encoding: {content_encoding or 'none'}")
                
                if content_encoding == 'zstd':
                    print("🗜️ Decompressing zstd...")
                    response_body = await response.body()
                    dctx = zstd.ZstdDecompressor()
                    decompressed = dctx.decompress(response_body)
                    response_text = decompressed.decode('utf-8')
                else:
                    response_text = await response.text()
                
                print(f"📄 Response length: {len(response_text)} chars")
                print(f"📄 Response content: {response_text}")
                
                try:
                    data = json.loads(response_text)
                except json.JSONDecodeError as e:
                    print(f"❌ JSON error: {e}")
                    return
                
                # Check response
                if 'data' in data and 'xdt_api__v1__feed__user_timeline_graphql_connection' in data['data']:
                    timeline = data['data']['xdt_api__v1__feed__user_timeline_graphql_connection']
                    edges = timeline.get('edges', [])
                    print(f"🎉 SUCCESS! Got {len(edges)} posts")
                    
                    if edges:
                        user_info = edges[0]['node']['user']
                        print(f"👤 {user_info.get('username')} - {user_info.get('full_name')}")
                        print(f"✅ Verified: {user_info.get('is_verified')}")
                
                elif 'errors' in data:
                    print(f"⚠️ Errors: {data['errors']}")
                
                else:
                    print(f"📋 Response keys: {list(data.keys())}")
                    
            except Exception as e:
                print(f"❌ Parse error: {e}")
        
        else:
            error_text = await response.text()
            print(f"❌ Failed: {error_text[:200]}")
    
    finally:
        if 'browser' in locals():
            await browser.close()
        print("🔒 Browser closed")

if __name__ == "__main__":
    asyncio.run(chrome_test())