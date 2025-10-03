#!/usr/bin/env python3
"""
Check available movies for recommendations.
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def check_movies():
    """Check available movies."""
    try:
        from src.database import AsyncSessionLocal
        from src.models import Movie, Rating
        from sqlalchemy import select, and_
        
        print("=" * 60)
        print("CHECKING AVAILABLE MOVIES FOR RECOMMENDATIONS")
        print("=" * 60)
        
        async with AsyncSessionLocal() as db:
            # Get user's rated movie IDs
            user_id = 1
            user_ratings_result = await db.execute(
                select(Rating.movie_id).where(Rating.user_id == user_id)
            )
            user_rated_movie_ids = {row[0] for row in user_ratings_result.fetchall()}
            
            print(f"User has rated {len(user_rated_movie_ids)} movies: {user_rated_movie_ids}")
            
            # Check movies with different rating thresholds
            thresholds = [9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 0.0]
            
            for threshold in thresholds:
                movies_result = await db.execute(
                    select(Movie).where(
                        and_(
                            Movie.vote_average >= threshold,
                            Movie.id.notin_(user_rated_movie_ids)
                        )
                    ).order_by(Movie.vote_average.desc()).limit(15)
                )
                movies = movies_result.scalars().all()
                
                print(f"\nMovies with rating >= {threshold}: {len(movies)}")
                for i, movie in enumerate(movies[:10], 1):
                    print(f"  {i}. {movie.title} ({movie.vote_average})")
                
                if len(movies) >= 10:
                    break
        
        print("\n" + "=" * 60)
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(check_movies())
    if not success:
        sys.exit(1)
