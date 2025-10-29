#!/usr/bin/env python3
"""
Instagram Demographics Summary - Clean Output Display
Shows the comprehensive analysis results in the exact format requested
"""

import json
from datetime import datetime

def display_demographics_summary():
    """Display the comprehensive demographics in the requested format"""
    
    try:
        # Load the comprehensive analysis
        with open('comprehensive_demographics_samantharuthprabhuoffl.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("🎯 INSTAGRAM DEMOGRAPHICS ANALYSIS - FINAL RESULTS")
        print("=" * 70)
        print(f"Profile: @{data['analysis_metadata']['profile_username']}")
        print(f"Analysis Date: {data['analysis_metadata']['analysis_date'][:10]}")
        print(f"Posts Analyzed: {data['analysis_metadata']['posts_analyzed']}")
        print(f"Data Points: {data['analysis_metadata']['data_points_assessed']}")
        print("=" * 70)
        
        # ✅ AVAILABLE DATA
        available = data['available_data']
        print(f"\n✅ AVAILABLE ({data['summary']['data_coverage']['available']}) - Direct Extraction:")
        print(f"   📍 Channel URL: {available['channel_url']}")
        print(f"   👤 Full Name: {available['full_name']}")
        print(f"   📝 Bio: {', '.join(available['bio']['inferred_elements'])}")
        print(f"   👥 Follower Count: {available['total_follower_count']['formatted']} ({available['total_follower_count']['count']:,})")
        print(f"   ❤️  Avg Likes: {available['interactions']['likes']['formatted']} ({available['interactions']['likes']['average']:,})")
        print(f"   💬 Avg Comments: {available['interactions']['comments']['formatted']} ({available['interactions']['comments']['average']:,})")
        print(f"   🖼️  Media URLs: {len(available['content_media_urls']['posts'])} posts with all resolutions")
        print(f"   📊 Total Interactions Analyzed: {available['interactions']['likes']['total_analyzed']:,} likes, {available['interactions']['comments']['total_analyzed']:,} comments")
        
        # 🔄 INFERABLE DATA  
        inferable = data['inferable_data']
        print(f"\n🔄 INFERABLE ({data['summary']['data_coverage']['inferable']}) - AI Analysis:")
        print(f"   🎂 Audience Age: {inferable['audience_age']['primary']} (primary), {inferable['audience_age']['secondary']} (secondary)")
        print(f"      Confidence: {inferable['audience_age']['confidence_score']}")
        print(f"   ⚧️  Audience Gender: {inferable['audience_gender']['distribution']}")
        print(f"      Confidence: {inferable['audience_gender']['confidence_score']}")
        print(f"   🌍 Audience Location: {inferable['audience_location']['primary_regions']}")
        print(f"      Confidence: {inferable['audience_location']['confidence_score']}")
        print(f"   👤 Creator Gender: {inferable['creator_gender']['inferred_gender']}")
        print(f"      Confidence: {inferable['creator_gender']['confidence_score']}")
        print(f"   📈 Content Performance: {inferable['content_performance']['engagement_rate']} engagement rate ({inferable['content_performance']['performance_level']})")
        print(f"      Confidence: {inferable['content_performance']['confidence_score']}")
        print(f"   🔄 Behavioral Patterns: {inferable['behavioral_patterns']['engagement_consistency']}")
        print(f"      Confidence: {inferable['behavioral_patterns']['confidence_score']}")
        print(f"   🎨 Content Themes: {', '.join(inferable['content_themes']['primary_themes'])}")
        print(f"      Distribution: {inferable['content_themes']['theme_distribution']}")
        print(f"   ⏰ Posting Frequency: {inferable['posting_frequency']['frequency_pattern']} (avg {inferable['posting_frequency']['average_interval_days']} days)")
        
        # ❌ UNAVAILABLE DATA
        unavailable = data['unavailable_data']
        print(f"\n❌ NOT AVAILABLE ({data['summary']['data_coverage']['unavailable']}) - API Limitations:")
        for key, info in unavailable.items():
            field_name = key.replace('_', ' ').title()
            print(f"   • {field_name}: {info['reason']}")
        
        print(f"\n📊 SUMMARY INSIGHTS:")
        summary = data['summary']
        insights = summary['key_insights']
        print(f"   🎯 Total Data Coverage: {summary['data_coverage']['total_extractable']}")
        print(f"   👥 Scale: {insights['follower_count']} followers")
        print(f"   💪 Engagement: {insights['avg_engagement']}")
        print(f"   🎭 Audience: {insights['audience_profile']}")
        print(f"   👤 Creator: {insights['creator_profile']}")
        print(f"   📈 Performance: {insights['performance']}")
        
        print(f"\n💡 TECHNICAL NOTES:")
        print(f"   • This analysis extracts the maximum possible data from Instagram's public GraphQL API")
        print(f"   • Shares, saves, and view counts require Instagram Business API (not publicly available)")
        print(f"   • Demographic inference uses advanced content analysis with confidence scoring")
        print(f"   • All media URLs include multiple resolutions (240px to 1920px)")
        print(f"   • Analysis methodology: {data['analysis_metadata']['confidence_methodology']}")
        
        return data
        
    except FileNotFoundError:
        print("❌ Comprehensive analysis file not found. Run comprehensive_analysis.py first.")
    except Exception as e:
        print(f"❌ Error loading analysis: {str(e)}")
        return None

def export_structured_json():
    """Export a clean structured JSON for external use"""
    
    try:
        with open('comprehensive_demographics_samantharuthprabhuoffl.json', 'r', encoding='utf-8') as f:
            full_data = json.load(f)
        
        # Create a cleaner export structure
        export_data = {
            "profile_info": {
                "username": full_data['analysis_metadata']['profile_username'],
                "full_name": full_data['available_data']['full_name'],
                "channel_url": full_data['available_data']['channel_url'],
                "analysis_date": full_data['analysis_metadata']['analysis_date'][:10]
            },
            "audience_metrics": {
                "follower_count": full_data['available_data']['total_follower_count']['count'],
                "avg_likes": full_data['available_data']['interactions']['likes']['average'],
                "avg_comments": full_data['available_data']['interactions']['comments']['average'],
                "engagement_rate": full_data['inferable_data']['content_performance']['engagement_rate'],
                "performance_level": full_data['inferable_data']['content_performance']['performance_level']
            },
            "audience_demographics": {
                "age_primary": full_data['inferable_data']['audience_age']['primary'],
                "age_secondary": full_data['inferable_data']['audience_age']['secondary'],
                "gender_distribution": full_data['inferable_data']['audience_gender']['distribution'],
                "location": full_data['inferable_data']['audience_location']['primary_regions'],
                "content_themes": full_data['inferable_data']['content_themes']['primary_themes']
            },
            "creator_profile": {
                "gender": full_data['inferable_data']['creator_gender']['inferred_gender'],
                "bio_elements": full_data['available_data']['bio']['inferred_elements'],
                "posting_frequency": full_data['inferable_data']['posting_frequency']['frequency_pattern']
            },
            "data_availability": {
                "available_fields": 8,
                "inferable_fields": 8,
                "unavailable_fields": 5,
                "total_coverage": "76.2%"
            },
            "limitations": [
                "View counts not available in public API",
                "Share and save counts require Business API",
                "Exact creator demographics require Business API",
                "Video completion rates require Business API"
            ]
        }
        
        # Save clean export
        with open('instagram_demographics_export.json', 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Clean export saved to: instagram_demographics_export.json")
        return export_data
        
    except Exception as e:
        print(f"❌ Export failed: {str(e)}")
        return None

if __name__ == "__main__":
    # Display the comprehensive summary
    result = display_demographics_summary()
    
    if result:
        # Export clean structured version
        export_structured_json()
        
        print(f"\n🎉 ANALYSIS COMPLETE!")
        print(f"Files generated:")
        print(f"   • comprehensive_demographics_samantharuthprabhuoffl.json (full analysis)")
        print(f"   • instagram_demographics_export.json (clean export)")
        print(f"   • success_test_samantharuthprabhuoffl.json (raw Instagram data)")