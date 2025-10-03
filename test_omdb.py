#!/usr/bin/env python3
"""
Test script for OMDb API integration.
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def test_omdb():
    """Test OMDb API integration."""
    try:
        from src.omdb_service import omdb_service
        
        print("=" * 60)
        print("TESTING OMDB API INTEGRATION")
        print("=" * 60)
        
        # Test API key
        print(f"API Key: {omdb_service.api_key}")
        print(f"Base URL: {omdb_service.base_url}")
        
        # Test search
        print("\n🔍 Testing Movie Search:")
        print("-" * 30)
        search_results = await omdb_service.search_movies("Batman", 1)
        print(f"Search Results: {len(search_results.get('results', []))} movies found")
        
        if search_results.get('results'):
            first_movie = search_results['results'][0]
            print(f"First Movie: {first_movie.get('title', 'N/A')}")
            print(f"Release Date: {first_movie.get('release_date', 'N/A')}")
            print(f"Rating: {first_movie.get('vote_average', 'N/A')}")
            print(f"Poster: {first_movie.get('poster_path', 'N/A')}")
        
        # Test popular movies
        print("\n🎬 Testing Popular Movies:")
        print("-" * 30)
        popular_results = await omdb_service.get_popular_movies(1)
        print(f"Popular Movies: {len(popular_results.get('results', []))} movies found")
        
        if popular_results.get('results'):
            for i, movie in enumerate(popular_results['results'][:3]):
                print(f"{i+1}. {movie.get('title', 'N/A')} ({movie.get('release_date', 'N/A')[:4]})")
        
        # Test movie details
        print("\n📋 Testing Movie Details:")
        print("-" * 30)
        movie_details = await omdb_service.get_movie_details_by_title("The Dark Knight")
        if movie_details:
            print(f"Title: {movie_details.get('title', 'N/A')}")
            print(f"Overview: {movie_details.get('overview', 'N/A')[:100]}...")
            print(f"Rating: {movie_details.get('vote_average', 'N/A')}")
            print(f"Votes: {movie_details.get('vote_count', 'N/A')}")
        else:
            print("Could not get movie details")
        
        print("\n" + "=" * 60)
        print("✅ OMDb API integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing OMDb API: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_omdb())
    if not success:
        sys.exit(1)
