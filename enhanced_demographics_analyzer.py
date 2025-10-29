"""
Enhanced Audience Demographics Analyzer with Comment Scraping
Fetches comments from posts to analyze audience engagement and demographic patterns.
"""

import asyncio
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
import urllib.parse
import zstandard as zstd
from playwright.async_api import async_playwright

class EnhancedDemographicsAnalyzer:
    def __init__(self):
        self.base_data = None
        self.comment_data = []
        self.follower_sample = []
        
    async def fetch_post_comments(self, post_id: str, media_id: str, csrf_token: str, page) -> Dict:
        """Fetch comments for a specific post to analyze audience engagement"""
        
        print(f"📝 Fetching comments for post {post_id[:10]}...")
        
        # Headers for comment request
        headers = {
            'accept': '*/*',
            'accept-encoding': 'gzip, deflate, br, zstd',
            'accept-language': 'en-US,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'referer': f'https://www.instagram.com/p/{media_id}/',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
            'x-csrftoken': csrf_token,
            'x-ig-app-id': '936619743392459',
            'x-fb-friendly-name': 'PolarisPostCommentsPaginationQuery'
        }
        
        # Variables for comment request
        variables = {
            "after": "",
            "before": None,
            "first": 50,
            "last": None,
            "media_id": post_id
        }
        
        # Payload for comment request
        payload = {
            'av': '17841477748488452',
            'hl': 'en',
            '__d': 'www',
            '__user': '0',
            '__a': '1',
            '__req': '1',
            'dpr': '1',
            '__ccg': 'EXCELLENT',
            '__rev': '1028820396',
            'fb_dtsg': 'NAfsIaRY2KEFMsjHilUTmsmMmnkmdqnP2N-XyZZRboc5rWrFZUeQJgw:17858225011064242:1760006658',
            'jazoest': '26517',
            'lsd': 'Br10VT5j7HYW9lEUyWNEeg',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'PolarisPostCommentsPaginationQuery',
            'variables': json.dumps(variables),
            'doc_id': '25531498899829322'  # Comments doc_id
        }
        
        try:
            response = await page.request.post(
                'https://www.instagram.com/graphql/query',
                headers=headers,
                data=urllib.parse.urlencode(payload)
            )
            
            if response.status == 200:
                # Handle zstd compression
                response_headers = response.headers
                content_encoding = response_headers.get('content-encoding', '')
                
                if 'zstd' in content_encoding:
                    response_bytes = await response.body()
                    dctx = zstd.ZstdDecompressor()
                    decompressed = dctx.decompress(response_bytes)
                    data = json.loads(decompressed.decode('utf-8'))
                else:
                    data = await response.json()
                
                return self._process_comments_data(data)
                
        except Exception as e:
            print(f"❌ Error fetching comments: {e}")
            
        return {}
    
    def _process_comments_data(self, data: Dict) -> Dict:
        """Process comment data to extract demographic indicators"""
        comment_analysis = {
            'total_comments': 0,
            'comment_languages': Counter(),
            'emoji_usage': Counter(),
            'username_patterns': Counter(),
            'engagement_types': Counter(),
            'comment_lengths': [],
            'user_locations': Counter(),
            'verified_commenters': 0
        }
        
        try:
            comments_data = data.get('data', {}).get('media', {}).get('edge_media_to_parent_comment', {})
            comments = comments_data.get('edges', [])
            
            for comment in comments:
                node = comment.get('node', {})
                comment_text = node.get('text', '')
                owner = node.get('owner', {})
                
                comment_analysis['total_comments'] += 1
                
                # Analyze comment text
                if comment_text:
                    comment_analysis['comment_lengths'].append(len(comment_text))
                    
                    # Emoji analysis
                    emojis = re.findall(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]', comment_text)
                    for emoji in emojis:
                        comment_analysis['emoji_usage'][emoji] += 1
                    
                    # Language detection (basic)
                    if re.search(r'[а-яё]', comment_text.lower()):
                        comment_analysis['comment_languages']['russian'] += 1
                    elif re.search(r'[à-ÿ]', comment_text.lower()):
                        comment_analysis['comment_languages']['spanish/french'] += 1
                    elif re.search(r'[ñáéíóúü]', comment_text.lower()):
                        comment_analysis['comment_languages']['spanish'] += 1
                    else:
                        comment_analysis['comment_languages']['english'] += 1
                    
                    # Engagement type
                    if any(word in comment_text.lower() for word in ['love', 'beautiful', 'gorgeous', 'amazing']):
                        comment_analysis['engagement_types']['positive'] += 1
                    elif '?' in comment_text:
                        comment_analysis['engagement_types']['question'] += 1
                    elif len(comment_text) > 100:
                        comment_analysis['engagement_types']['detailed'] += 1
                    else:
                        comment_analysis['engagement_types']['short'] += 1
                
                # User analysis
                username = owner.get('username', '')
                if username:
                    # Username pattern analysis for demographic hints
                    if re.search(r'\d{4}$', username):  # Ends with year
                        year = int(username[-4:])
                        if 1990 <= year <= 2010:
                            comment_analysis['username_patterns']['birth_year_millennial'] += 1
                        elif 2000 <= year <= 2024:
                            comment_analysis['username_patterns']['birth_year_genz'] += 1
                    
                    if any(word in username.lower() for word in ['girl', 'queen', 'princess', 'beauty']):
                        comment_analysis['username_patterns']['female_indicators'] += 1
                    elif any(word in username.lower() for word in ['boy', 'king', 'bro', 'dude']):
                        comment_analysis['username_patterns']['male_indicators'] += 1
                
                # Verified status
                if owner.get('is_verified', False):
                    comment_analysis['verified_commenters'] += 1
            
        except Exception as e:
            print(f"❌ Error processing comments: {e}")
        
        return comment_analysis
    
    async def analyze_follower_sample(self, username: str, csrf_token: str, page) -> Dict:
        """Analyze a sample of followers for demographic insights"""
        
        print(f"👥 Analyzing follower sample for @{username}...")
        
        follower_analysis = {
            'sample_size': 0,
            'profile_pic_analysis': Counter(),
            'bio_keywords': Counter(),
            'location_indicators': Counter(),
            'follower_counts': [],
            'account_types': Counter(),
            'gender_indicators': Counter()
        }
        
        # This would require the followers endpoint - for now, return empty analysis
        # In a full implementation, you'd fetch followers and analyze their profiles
        
        return follower_analysis
    
    def analyze_comprehensive_demographics(self, base_data: Dict, comment_data: List[Dict]) -> Dict:
        """Combine all data sources for comprehensive demographic analysis"""
        
        comprehensive_analysis = {
            'age_distribution': {
                'gen_z': 0,      # 18-25
                'millennial': 0,  # 26-40
                'gen_x': 0       # 40+
            },
            'gender_distribution': {
                'female_leaning': 0,
                'male_leaning': 0,
                'neutral': 0
            },
            'geographic_distribution': Counter(),
            'interest_categories': Counter(),
            'engagement_behavior': {
                'high_engagers': 0,
                'casual_engagers': 0,
                'lurkers': 0
            },
            'language_preferences': Counter(),
            'platform_usage_patterns': {},
            'brand_affinity': Counter()
        }
        
        # Analyze comment data for demographic indicators
        total_comments = 0
        for comment_analysis in comment_data:
            total_comments += comment_analysis.get('total_comments', 0)
            
            # Age indicators from usernames
            if comment_analysis.get('username_patterns', {}).get('birth_year_genz', 0) > 0:
                comprehensive_analysis['age_distribution']['gen_z'] += comment_analysis['username_patterns']['birth_year_genz']
            if comment_analysis.get('username_patterns', {}).get('birth_year_millennial', 0) > 0:
                comprehensive_analysis['age_distribution']['millennial'] += comment_analysis['username_patterns']['birth_year_millennial']
            
            # Gender indicators
            female_indicators = comment_analysis.get('username_patterns', {}).get('female_indicators', 0)
            male_indicators = comment_analysis.get('username_patterns', {}).get('male_indicators', 0)
            
            comprehensive_analysis['gender_distribution']['female_leaning'] += female_indicators
            comprehensive_analysis['gender_distribution']['male_leaning'] += male_indicators
            comprehensive_analysis['gender_distribution']['neutral'] += (
                comment_analysis.get('total_comments', 0) - female_indicators - male_indicators
            )
            
            # Language preferences
            for lang, count in comment_analysis.get('comment_languages', {}).items():
                comprehensive_analysis['language_preferences'][lang] += count
            
            # Engagement behavior
            detailed_comments = comment_analysis.get('engagement_types', {}).get('detailed', 0)
            positive_comments = comment_analysis.get('engagement_types', {}).get('positive', 0)
            short_comments = comment_analysis.get('engagement_types', {}).get('short', 0)
            
            comprehensive_analysis['engagement_behavior']['high_engagers'] += detailed_comments
            comprehensive_analysis['engagement_behavior']['casual_engagers'] += positive_comments
            comprehensive_analysis['engagement_behavior']['lurkers'] += short_comments
        
        # Calculate percentages
        if total_comments > 0:
            for category in comprehensive_analysis['age_distribution']:
                comprehensive_analysis['age_distribution'][category] = (
                    comprehensive_analysis['age_distribution'][category] / total_comments * 100
                )
            
            for category in comprehensive_analysis['gender_distribution']:
                comprehensive_analysis['gender_distribution'][category] = (
                    comprehensive_analysis['gender_distribution'][category] / total_comments * 100
                )
        
        return comprehensive_analysis
    
    async def run_enhanced_analysis(self, data_file: str = "success_test_samantharuthprabhuoffl.json"):
        """Run enhanced demographic analysis with comment scraping"""
        
        # Load base data
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                self.base_data = json.load(f)
            print("✅ Loaded base Instagram data")
        except Exception as e:
            print(f"❌ Error loading base data: {e}")
            return None
        
        # Setup browser for comment scraping
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(headless=False)
        page = await browser.new_page()
        
        try:
            # Navigate to Instagram
            await page.goto('https://www.instagram.com/samantharuthprabhuoffl/?hl=en')
            await page.wait_for_timeout(3000)
            
            # Get CSRF token
            cookies = await page.context.cookies()
            csrf_token = None
            for cookie in cookies:
                if cookie['name'] == 'csrftoken':
                    csrf_token = cookie['value']
                    break
            
            if not csrf_token:
                print("❌ Could not extract CSRF token")
                return None
            
            # Analyze comments from recent posts
            posts_data = self.base_data.get('posts_timeline_data', {}).get('xdt_api__v1__feed__user_timeline_graphql_connection', {}).get('edges', [])
            
            comment_analyses = []
            for i, post in enumerate(posts_data[:3]):  # Analyze first 3 posts
                node = post.get('node', {})
                post_id = node.get('pk')
                media_code = node.get('code')
                
                if post_id and media_code:
                    comment_analysis = await self.fetch_post_comments(post_id, media_code, csrf_token, page)
                    if comment_analysis:
                        comment_analyses.append(comment_analysis)
                
                await page.wait_for_timeout(2000)  # Rate limiting
            
            # Generate comprehensive analysis
            comprehensive_demographics = self.analyze_comprehensive_demographics(self.base_data, comment_analyses)
            
            # Print results
            self.print_enhanced_report(comprehensive_demographics, comment_analyses)
            
            # Save to file
            report_data = {
                'analysis_timestamp': datetime.now().isoformat(),
                'comprehensive_demographics': comprehensive_demographics,
                'comment_analyses': comment_analyses,
                'analysis_type': 'enhanced_with_comments'
            }
            
            with open('enhanced_demographics_report.json', 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
            
            print("📁 Enhanced report saved to 'enhanced_demographics_report.json'")
            
        except Exception as e:
            print(f"❌ Error during enhanced analysis: {e}")
        
        finally:
            await browser.close()
    
    def print_enhanced_report(self, demographics: Dict, comment_analyses: List[Dict]):
        """Print enhanced demographic analysis report"""
        
        print("\n" + "="*90)
        print("🚀 ENHANCED AUDIENCE DEMOGRAPHICS ANALYSIS REPORT")
        print("="*90)
        
        # Age Distribution
        age_dist = demographics.get('age_distribution', {})
        print(f"\n👶 AGE DISTRIBUTION ESTIMATES:")
        for age_group, percentage in age_dist.items():
            print(f"   {age_group.replace('_', ' ').title()}: {percentage:.1f}%")
        
        # Gender Distribution
        gender_dist = demographics.get('gender_distribution', {})
        print(f"\n⚥ GENDER DISTRIBUTION ESTIMATES:")
        for gender, percentage in gender_dist.items():
            print(f"   {gender.replace('_', ' ').title()}: {percentage:.1f}%")
        
        # Language Preferences
        lang_prefs = demographics.get('language_preferences', Counter())
        if lang_prefs:
            print(f"\n🌍 LANGUAGE PREFERENCES:")
            for lang, count in lang_prefs.most_common(3):
                print(f"   {lang.title()}: {count} comments")
        
        # Engagement Behavior
        engagement = demographics.get('engagement_behavior', {})
        print(f"\n💬 ENGAGEMENT BEHAVIOR:")
        total_engagement = sum(engagement.values())
        if total_engagement > 0:
            for behavior, count in engagement.items():
                percentage = (count / total_engagement) * 100
                print(f"   {behavior.replace('_', ' ').title()}: {percentage:.1f}%")
        
        # Comment Analysis Summary
        total_comments_analyzed = sum(ca.get('total_comments', 0) for ca in comment_analyses)
        if total_comments_analyzed > 0:
            print(f"\n📊 COMMENT ANALYSIS SUMMARY:")
            print(f"   Total Comments Analyzed: {total_comments_analyzed:,}")
            print(f"   Posts Analyzed: {len(comment_analyses)}")
            
            # Top emojis across all comments
            all_emojis = Counter()
            for ca in comment_analyses:
                all_emojis.update(ca.get('emoji_usage', {}))
            
            if all_emojis:
                print(f"   Top Emojis Used:")
                for emoji, count in all_emojis.most_common(5):
                    print(f"     {emoji}: {count} times")
        
        print("\n" + "="*90)

async def main():
    """Main function to run enhanced demographic analysis"""
    analyzer = EnhancedDemographicsAnalyzer()
    await analyzer.run_enhanced_analysis()

if __name__ == "__main__":
    asyncio.run(main())