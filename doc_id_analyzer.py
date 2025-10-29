"""
Instagram Doc ID Analyzer
Helps identify what different doc_id values do by analyzing GraphQL responses
"""

import asyncio
import json
from typing import Dict, Any
from advanced_scraper import AdvancedInstagramScraper

class DocIdAnalyzer:
    """Analyze Instagram doc_ids to understand their purpose"""
    
    def __init__(self, app_id: str):
        self.app_id = app_id
        
    async def test_doc_id(self, doc_id: str, username: str = "instagram") -> Dict[str, Any]:
        """Test a specific doc_id and analyze the response"""
        
        # Create temporary scraper with single doc_id
        doc_ids = {'test': doc_id}
        scraper = AdvancedInstagramScraper(self.app_id, doc_ids)
        
        try:
            await scraper.setup_browser()
            await scraper.get_csrf_token()
            
            # Test different variable combinations
            test_cases = [
                {
                    'name': 'Profile Query',
                    'variables': {'username': username}
                },
                {
                    'name': 'Media Query', 
                    'variables': {'username': username, 'first': 12}
                },
                {
                    'name': 'ID-based Query',
                    'variables': {'id': username, 'first': 12}
                },
                {
                    'name': 'User ID Query',
                    'variables': {'user_id': username}
                }
            ]
            
            results = {
                'doc_id': doc_id,
                'test_results': [],
                'analysis': {}
            }
            
            for test_case in test_cases:
                print(f"🧪 Testing {test_case['name']} with doc_id: {doc_id}")
                
                response = await scraper.make_graphql_request('test', test_case['variables'])
                
                test_result = {
                    'test_name': test_case['name'],
                    'variables': test_case['variables'],
                    'success': response is not None,
                    'response_keys': [],
                    'data_type': 'unknown'
                }
                
                if response:
                    # Analyze response structure
                    test_result['response_keys'] = list(response.keys())
                    test_result['data_type'] = self.analyze_response_type(response)
                    
                    print(f"✅ Success: {test_case['name']} - Detected: {test_result['data_type']}")
                else:
                    print(f"❌ Failed: {test_case['name']}")
                
                results['test_results'].append(test_result)
            
            # Overall analysis
            successful_tests = [t for t in results['test_results'] if t['success']]
            if successful_tests:
                data_types = [t['data_type'] for t in successful_tests]
                most_common_type = max(set(data_types), key=data_types.count)
                
                results['analysis'] = {
                    'likely_purpose': most_common_type,
                    'success_rate': len(successful_tests) / len(test_cases),
                    'best_variables': successful_tests[0]['variables'] if successful_tests else None
                }
                
                print(f"📊 Analysis: This doc_id likely handles {most_common_type}")
            else:
                results['analysis'] = {
                    'likely_purpose': 'unknown/failed',
                    'success_rate': 0,
                    'best_variables': None
                }
                print(f"❌ No successful tests for doc_id: {doc_id}")
            
            return results
            
        except Exception as e:
            print(f"❌ Error testing doc_id {doc_id}: {e}")
            return {'error': str(e)}
        finally:
            await scraper.close()
    
    def analyze_response_type(self, response: Dict[str, Any]) -> str:
        """Analyze GraphQL response to determine data type"""
        try:
            # Look for common patterns in response
            response_str = json.dumps(response).lower()
            
            # Check for specific data patterns
            if 'edge_followed_by' in response_str and 'edge_follow' in response_str:
                return 'user_profile'
            elif 'edge_owner_to_timeline_media' in response_str:
                return 'user_media'
            elif 'shortcode' in response_str and 'display_url' in response_str:
                return 'post_details'
            elif 'edge_follow' in response_str and 'edges' in response_str:
                return 'followers_following'
            elif 'reels' in response_str or 'stories' in response_str:
                return 'user_stories'
            elif 'user' in response_str and 'username' in response_str:
                return 'user_data'
            elif 'data' in response and response['data']:
                return 'generic_data'
            else:
                return 'unknown'
                
        except Exception:
            return 'analysis_error'

async def main():
    """Interactive doc_id analyzer"""
    print("🔍 Instagram Doc ID Analyzer")
    print("=" * 50)
    
    # Get app ID
    app_id = input("Enter Instagram App ID: ").strip()
    if not app_id:
        print("❌ App ID is required")
        return
    
    analyzer = DocIdAnalyzer(app_id)
    
    while True:
        print("\n" + "=" * 50)
        doc_id = input("Enter doc_id to analyze (or 'quit' to exit): ").strip()
        
        if doc_id.lower() in ['quit', 'exit', 'q']:
            break
            
        if not doc_id:
            continue
        
        # Optional: custom username for testing
        username = input("Enter username for testing (default: instagram): ").strip()
        if not username:
            username = "instagram"
        
        print(f"\n🧪 Analyzing doc_id: {doc_id}")
        print(f"🎯 Testing with username: {username}")
        
        results = await analyzer.test_doc_id(doc_id, username)
        
        # Save results to file
        filename = f"doc_id_analysis_{doc_id}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Results saved to: {filename}")
        
        # Print summary
        if 'analysis' in results:
            analysis = results['analysis']
            print(f"\n📋 Summary:")
            print(f"Purpose: {analysis['likely_purpose']}")
            print(f"Success Rate: {analysis['success_rate']:.1%}")
            if analysis['best_variables']:
                print(f"Best Variables: {analysis['best_variables']}")

if __name__ == "__main__":
    asyncio.run(main())