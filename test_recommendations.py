#!/usr/bin/env python3
"""
Test script for recommendation system.
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def test_recommendations():
    """Test recommendation system."""
    try:
        from src.database import AsyncSessionLocal
        from src.recommendation_engine import recommendation_engine
        from src.models import User, Rating, Movie
        from sqlalchemy import select
        
        print("=" * 60)
        print("TESTING RECOMMENDATION SYSTEM")
        print("=" * 60)
        
        async with AsyncSessionLocal() as db:
            # Get the user
            user_result = await db.execute(select(User).where(User.username == "Catherine18_"))
            user = user_result.scalar_one_or_none()
            
            if not user:
                print(" User not found!")
                return False
                
            print(f"Found user: {user.username} (ID: {user.id})")
            
            # Get user's ratings
            ratings_result = await db.execute(
                select(Rating, Movie.title)
                .join(Movie, Rating.movie_id == Movie.id)
                .where(Rating.user_id == user.id)
            )
            ratings = ratings_result.all()
            
            print(f"\n User's Ratings ({len(ratings)} total):")
            print("-" * 40)
            for rating, movie_title in ratings:
                print(f"  • {movie_title}: {rating.rating} stars")
            
            # Test recommendation engine
            print(f"\n Testing Recommendation Engine:")
            print("-" * 40)
            
            try:
                recommendations = await recommendation_engine.get_recommendations_for_user(
                    db, user.id, 10
                )
                
                print(f"Generated {len(recommendations)} recommendations:")
                for i, rec in enumerate(recommendations, 1):
                    movie = rec["movie"]
                    score = rec["similarity_score"]
                    print(f"  {i}. {movie.title} (Similarity: {score:.3f})")
                    
                if len(recommendations) == 0:
                    print(" No recommendations generated - this might be why the button doesn't work")
                    
            except Exception as e:
                print(f"Error generating recommendations: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        print("\n" + "=" * 60)
        print("Recommendation test completed!")
        return True
        
    except Exception as e:
        print(f"Error testing recommendations: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_recommendations())
    if not success:
        sys.exit(1)
