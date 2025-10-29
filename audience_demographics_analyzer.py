"""
Instagram Audience Demographics Analyzer
Infers audience demographics from available public data using multiple analysis methods.
"""

import json
import re
import asyncio
from datetime import datetime, timezone
from collections import Counter, defaultdict
import statistics
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import urllib.parse
import zstandard as zstd
from playwright.async_api import async_playwright

@dataclass
class DemographicInsights:
    """Container for demographic analysis results"""
    engagement_patterns: Dict
    content_analysis: Dict
    temporal_patterns: Dict
    audience_indicators: Dict
    estimated_demographics: Dict

class AudienceDemographicsAnalyzer:
    def __init__(self, data_file: str = "success_test_samantharuthprabhuoffl.json"):
        self.data_file = data_file
        self.profile_data = None
        self.posts_data = None
        
    def load_data(self):
        """Load the extracted Instagram data"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.profile_data = data.get('profile_info_data', {}).get('data', {}).get('user', {})
            self.posts_data = data.get('posts_timeline_data', {}).get('xdt_api__v1__feed__user_timeline_graphql_connection', {}).get('edges', [])
            
            print(f" Loaded {len(self.posts_data)} posts for analysis")
            return True
            
        except Exception as e:
            print(f" Error loading data: {e}")
            return False
    
    def analyze_engagement_patterns(self) -> Dict:
        """Analyze engagement patterns to infer audience behavior"""
        if not self.posts_data:
            return {}
        
        engagement_data = {
            'like_counts': [],
            'comment_counts': [],
            'engagement_rates': [],
            'high_engagement_posts': [],
            'content_types': Counter(),
            'posting_times': [],
            'caption_lengths': []
        }
        
        total_followers = self.profile_data.get('follower_count', 1)
        
        for post in self.posts_data:
            node = post.get('node', {})
            
            # Engagement metrics
            like_count = node.get('like_count', 0) or 0
            comment_count = node.get('comment_count', 0) or 0
            
            if like_count > 0:
                engagement_data['like_counts'].append(like_count)
                engagement_rate = (like_count + comment_count) / total_followers * 100
                engagement_data['engagement_rates'].append(engagement_rate)
                
                if engagement_rate > 2.0:  # High engagement threshold
                    engagement_data['high_engagement_posts'].append({
                        'post_id': node.get('pk'),
                        'engagement_rate': engagement_rate,
                        'caption': node.get('caption', {}).get('text', '')[:100]
                    })
            
            if comment_count > 0:
                engagement_data['comment_counts'].append(comment_count)
            
            # Content type analysis
            if node.get('carousel_media'):
                engagement_data['content_types']['carousel'] += 1
            elif node.get('video_versions'):
                engagement_data['content_types']['video'] += 1
            else:
                engagement_data['content_types']['image'] += 1
            
            # Posting time analysis
            taken_at = node.get('taken_at')
            if taken_at:
                dt = datetime.fromtimestamp(taken_at, tz=timezone.utc)
                engagement_data['posting_times'].append({
                    'hour': dt.hour,
                    'day_of_week': dt.weekday(),
                    'timestamp': taken_at
                })
            
            # Caption analysis
            caption_text = node.get('caption', {}).get('text', '')
            if caption_text:
                engagement_data['caption_lengths'].append(len(caption_text))
        
        # Calculate statistics
        if engagement_data['like_counts']:
            engagement_data['avg_likes'] = statistics.mean(engagement_data['like_counts'])
            engagement_data['median_likes'] = statistics.median(engagement_data['like_counts'])
        
        if engagement_data['comment_counts']:
            engagement_data['avg_comments'] = statistics.mean(engagement_data['comment_counts'])
            engagement_data['median_comments'] = statistics.median(engagement_data['comment_counts'])
        
        if engagement_data['engagement_rates']:
            engagement_data['avg_engagement_rate'] = statistics.mean(engagement_data['engagement_rates'])
        
        return engagement_data
    
    def analyze_content_themes(self) -> Dict:
        """Analyze content themes to infer audience interests"""
        themes = {
            'keywords': Counter(),
            'hashtags': Counter(),
            'mentions': Counter(),
            'content_themes': Counter(),
            'language_style': defaultdict(int)
        }
        
        # Define theme keywords for demographic inference
        theme_keywords = {
            'fitness': ['workout', 'gym', 'fitness', 'health', 'exercise', 'training'],
            'beauty': ['makeup', 'skincare', 'beauty', 'cosmetics', 'glam'],
            'lifestyle': ['life', 'day', 'morning', 'routine', 'lifestyle'],
            'travel': ['travel', 'trip', 'vacation', 'adventure', 'explore'],
            'food': ['food', 'recipe', 'cooking', 'eat', 'delicious'],
            'fashion': ['outfit', 'style', 'fashion', 'look', 'wear'],
            'motivation': ['motivation', 'inspire', 'success', 'goals', 'achieve'],
            'wellness': ['wellness', 'mental', 'peace', 'meditation', 'mindful']
        }
        
        for post in self.posts_data:
            caption_text = post.get('node', {}).get('caption', {}).get('text', '').lower()
            
            if not caption_text:
                continue
            
            # Extract hashtags
            hashtags = re.findall(r'#(\w+)', caption_text)
            for hashtag in hashtags:
                themes['hashtags'][hashtag] += 1
            
            # Extract mentions
            mentions = re.findall(r'@(\w+)', caption_text)
            for mention in mentions:
                themes['mentions'][mention] += 1
            
            # Analyze content themes
            for theme, keywords in theme_keywords.items():
                for keyword in keywords:
                    if keyword in caption_text:
                        themes['content_themes'][theme] += 1
            
            # Language style analysis
            if '❤️' in caption_text or '💖' in caption_text:
                themes['language_style']['emotional_emojis'] += 1
            if '✨' in caption_text:
                themes['language_style']['sparkle_emojis'] += 1
            if len(caption_text.split()) > 50:
                themes['language_style']['long_captions'] += 1
            if caption_text.count('!') > 2:
                themes['language_style']['enthusiastic'] += 1
        
        return themes
    
    def analyze_temporal_patterns(self) -> Dict:
        """Analyze posting patterns to infer audience activity times"""
        temporal = {
            'posting_hours': Counter(),
            'posting_days': Counter(),
            'posting_frequency': {},
            'peak_times': [],
            'audience_timezone_hints': []
        }
        
        posting_times = []
        
        for post in self.posts_data:
            taken_at = post.get('node', {}).get('taken_at')
            if taken_at:
                dt = datetime.fromtimestamp(taken_at, tz=timezone.utc)
                posting_times.append(dt)
                
                temporal['posting_hours'][dt.hour] += 1
                temporal['posting_days'][dt.weekday()] += 1
        
        # Find peak posting hours (likely when audience is most active)
        if temporal['posting_hours']:
            peak_hours = temporal['posting_hours'].most_common(3)
            temporal['peak_times'] = peak_hours
            
            # Infer timezone/region based on peak hours
            for hour, count in peak_hours:
                if 6 <= hour <= 10:
                    temporal['audience_timezone_hints'].append('Morning active (possibly US/Europe)')
                elif 12 <= hour <= 16:
                    temporal['audience_timezone_hints'].append('Afternoon active (possibly Asia/Europe)')
                elif 18 <= hour <= 22:
                    temporal['audience_timezone_hints'].append('Evening active (global/US)')
        
        # Calculate posting frequency
        if len(posting_times) > 1:
            posting_times.sort()
            intervals = []
            for i in range(1, len(posting_times)):
                interval = (posting_times[i] - posting_times[i-1]).days
                intervals.append(interval)
            
            if intervals:
                temporal['posting_frequency'] = {
                    'avg_days_between_posts': statistics.mean(intervals),
                    'median_days_between_posts': statistics.median(intervals),
                    'posting_consistency': 'high' if statistics.stdev(intervals) < 3 else 'moderate'
                }
        
        return temporal
    
    def infer_audience_demographics(self, engagement_data: Dict, content_themes: Dict, temporal_data: Dict) -> Dict:
        """Infer audience demographics from all available data"""
        demographics = {
            'age_indicators': {},
            'gender_indicators': {},
            'interest_indicators': {},
            'geographic_indicators': {},
            'behavior_indicators': {},
            'confidence_scores': {}
        }
        
        # Age indicators from content themes and engagement
        age_signals = {
            'young_adult': 0,  # 18-25
            'adult': 0,        # 26-35
            'mature': 0        # 35+
        }
        
        # Young adult indicators
        if content_themes['content_themes'].get('fitness', 0) > 2:
            age_signals['young_adult'] += 2
        if content_themes['language_style']['emotional_emojis'] > 5:
            age_signals['young_adult'] += 1
        if engagement_data.get('avg_engagement_rate', 0) > 3:
            age_signals['young_adult'] += 1
        
        # Adult indicators
        if content_themes['content_themes'].get('lifestyle', 0) > 3:
            age_signals['adult'] += 2
        if content_themes['content_themes'].get('wellness', 0) > 1:
            age_signals['adult'] += 1
        
        # Mature indicators
        if content_themes['content_themes'].get('motivation', 0) > 2:
            age_signals['mature'] += 1
        if content_themes['language_style']['long_captions'] > 3:
            age_signals['mature'] += 1
        
        demographics['age_indicators'] = age_signals
        
        # Gender indicators (based on content themes)
        gender_signals = {'female_leaning': 0, 'male_leaning': 0, 'neutral': 0}
        
        if content_themes['content_themes'].get('beauty', 0) > 1:
            gender_signals['female_leaning'] += 3
        if content_themes['content_themes'].get('fashion', 0) > 1:
            gender_signals['female_leaning'] += 2
        if content_themes['content_themes'].get('wellness', 0) > 1:
            gender_signals['female_leaning'] += 1
        
        demographics['gender_indicators'] = gender_signals
        
        # Interest indicators
        top_interests = content_themes['content_themes'].most_common(5)
        demographics['interest_indicators'] = dict(top_interests)
        
        # Geographic indicators from posting times
        if temporal_data['audience_timezone_hints']:
            demographics['geographic_indicators'] = temporal_data['audience_timezone_hints']
        
        # Behavior indicators
        demographics['behavior_indicators'] = {
            'high_engagement_audience': engagement_data.get('avg_engagement_rate', 0) > 2,
            'active_commenters': engagement_data.get('avg_comments', 0) > 100,
            'consistent_posting_response': temporal_data.get('posting_frequency', {}).get('posting_consistency') == 'high'
        }
        
        # Calculate confidence scores
        total_posts = len(self.posts_data)
        demographics['confidence_scores'] = {
            'age_confidence': min(sum(age_signals.values()) / 10, 1.0),
            'interest_confidence': min(sum(content_themes['content_themes'].values()) / total_posts, 1.0),
            'behavior_confidence': min(len([x for x in demographics['behavior_indicators'].values() if x]) / 3, 1.0)
        }
        
        return demographics
    
    def generate_demographic_report(self) -> DemographicInsights:
        """Generate comprehensive demographic analysis report"""
        if not self.load_data():
            return None
        
        print(" Analyzing engagement patterns...")
        engagement_data = self.analyze_engagement_patterns()
        
        print(" Analyzing content themes...")
        content_themes = self.analyze_content_themes()
        
        print(" Analyzing temporal patterns...")
        temporal_data = self.analyze_temporal_patterns()
        
        print(" Inferring audience demographics...")
        demographics = self.infer_audience_demographics(engagement_data, content_themes, temporal_data)
        
        return DemographicInsights(
            engagement_patterns=engagement_data,
            content_analysis=content_themes,
            temporal_patterns=temporal_data,
            audience_indicators=demographics,
            estimated_demographics=self._create_demographic_summary(demographics)
        )
    
    def _create_demographic_summary(self, demographics: Dict) -> Dict:
        """Create a readable demographic summary"""
        summary = {}
        
        # Age estimation
        age_scores = demographics['age_indicators']
        likely_age = max(age_scores.items(), key=lambda x: x[1]) if age_scores else ('unknown', 0)
        summary['likely_primary_age_group'] = likely_age[0]
        summary['age_confidence'] = demographics['confidence_scores'].get('age_confidence', 0)
        
        # Gender estimation
        gender_scores = demographics['gender_indicators']
        likely_gender = max(gender_scores.items(), key=lambda x: x[1]) if gender_scores else ('neutral', 0)
        summary['likely_gender_lean'] = likely_gender[0]
        
        # Top interests
        summary['primary_interests'] = list(demographics['interest_indicators'].keys())[:3]
        
        # Geographic hints
        summary['geographic_hints'] = demographics.get('geographic_indicators', [])
        
        # Engagement level
        summary['audience_engagement_level'] = (
            'high' if demographics['behavior_indicators'].get('high_engagement_audience', False)
            else 'moderate'
        )
        
        return summary
    
    def print_report(self, insights: DemographicInsights):
        """Print a formatted demographic analysis report"""
        print("\n" + "="*80)
        print(" AUDIENCE DEMOGRAPHICS ANALYSIS REPORT")
        print("="*80)
        
        # Profile Overview
        if self.profile_data:
            print(f"\n👤 PROFILE: @{self.profile_data.get('username', 'unknown')}")
            print(f"📝 Full Name: {self.profile_data.get('full_name', 'Unknown')}")
            print(f"👥 Followers: {self.profile_data.get('follower_count', 0):,}")
            print(f"✅ Verified: {self.profile_data.get('is_verified', False)}")
        
        # Estimated Demographics
        demo = insights.estimated_demographics
        print(f"\n ESTIMATED AUDIENCE DEMOGRAPHICS:")
        print(f"   Age Group: {demo.get('likely_primary_age_group', 'Unknown').replace('_', ' ').title()}")
        print(f"   Gender Lean: {demo.get('likely_gender_lean', 'Unknown').replace('_', ' ').title()}")
        print(f"   Engagement Level: {demo.get('audience_engagement_level', 'Unknown').title()}")
        print(f"   Primary Interests: {', '.join(demo.get('primary_interests', []))}")
        
        # Confidence Scores
        confidence = insights.audience_indicators.get('confidence_scores', {})
        print(f"\n CONFIDENCE SCORES:")
        print(f"   Age Analysis: {confidence.get('age_confidence', 0):.1%}")
        print(f"   Interest Analysis: {confidence.get('interest_confidence', 0):.1%}")
        print(f"   Behavior Analysis: {confidence.get('behavior_confidence', 0):.1%}")
        
        # Engagement Analysis
        engagement = insights.engagement_patterns
        print(f"\n ENGAGEMENT ANALYSIS:")
        if engagement.get('avg_likes'):
            print(f"   Average Likes: {engagement['avg_likes']:,.0f}")
        if engagement.get('avg_comments'):
            print(f"   Average Comments: {engagement['avg_comments']:,.0f}")
        if engagement.get('avg_engagement_rate'):
            print(f"   Avg Engagement Rate: {engagement['avg_engagement_rate']:.2f}%")
        
        # Content Themes
        themes = insights.content_analysis.get('content_themes', Counter())
        if themes:
            print(f"\n TOP CONTENT THEMES:")
            for theme, count in themes.most_common(5):
                print(f"   {theme.title()}: {count} posts")
        
        # Posting Patterns
        temporal = insights.temporal_patterns
        if temporal.get('peak_times'):
            print(f"\n POSTING PATTERNS:")
            print("   Peak Hours (UTC):")
            for hour, count in temporal['peak_times']:
                print(f"     {hour:02d}:00 - {count} posts")
        
        if temporal.get('audience_timezone_hints'):
            print(f"   Geographic Hints:")
            for hint in temporal['audience_timezone_hints']:
                print(f"     • {hint}")
        
        print("\n" + "="*80)

async def main():
    """Main function to run demographic analysis"""
    analyzer = AudienceDemographicsAnalyzer()
    
    print(" Starting Audience Demographics Analysis...")
    insights = analyzer.generate_demographic_report()
    
    if insights:
        analyzer.print_report(insights)
        
        # Save detailed report to JSON
        report_data = {
            'analysis_timestamp': datetime.now().isoformat(),
            'profile_username': analyzer.profile_data.get('username') if analyzer.profile_data else 'unknown',
            'engagement_patterns': insights.engagement_patterns,
            'content_analysis': dict(insights.content_analysis['content_themes']),
            'temporal_patterns': insights.temporal_patterns,
            'demographic_indicators': insights.audience_indicators,
            'estimated_demographics': insights.estimated_demographics
        }
        
        # Convert Counter objects to dicts for JSON serialization
        for key, value in report_data.items():
            if isinstance(value, dict):
                for subkey, subvalue in value.items():
                    if isinstance(subvalue, Counter):
                        report_data[key][subkey] = dict(subvalue)
        
        with open('audience_demographics_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print("📁 Detailed report saved to 'audience_demographics_report.json'")
    else:
        print(" Failed to generate demographic analysis")

if __name__ == "__main__":
    asyncio.run(main())