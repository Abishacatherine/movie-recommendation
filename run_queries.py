#!/usr/bin/env python3
"""
Interactive SQLAlchemy query runner.
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def run_queries():
    """Run custom SQLAlchemy queries."""
    try:
        from src.database import AsyncSessionLocal
        from src.models import User, Movie, Rating
        from sqlalchemy import select, func, text
        
        print("=" * 60)
        print("SQLALCHEMY QUERY RUNNER")
        print("=" * 60)
        
        async with AsyncSessionLocal() as db:
            print("✅ Connected to database!")
            print("\n🔍 Available tables: users, movies, ratings")
            print("📝 You can modify this script to run your own queries\n")
            
            # Example 1: Count records
            print("📊 RECORD COUNTS:")
            print("-" * 30)
            
            users_count = await db.execute(select(func.count(User.id)))
            movies_count = await db.execute(select(func.count(Movie.id)))
            ratings_count = await db.execute(select(func.count(Rating.id)))
            
            print(f"Users: {users_count.scalar()}")
            print(f"Movies: {movies_count.scalar()}")
            print(f"Ratings: {ratings_count.scalar()}")
            
            # Example 2: Your ratings
            print(f"\n🎬 YOUR RATINGS:")
            print("-" * 30)
            
            your_ratings = await db.execute(
                select(User.username, Movie.title, Rating.rating, Rating.created_at)
                .join(Rating, User.id == Rating.user_id)
                .join(Movie, Rating.movie_id == Movie.id)
                .where(User.username == "Catherine18_")
                .order_by(Rating.rating.desc())
            )
            
            for username, title, rating, created_at in your_ratings:
                print(f"  • {title}: {rating} stars ({created_at.strftime('%Y-%m-%d')})")
            
            # Example 3: Movies by genre
            print(f"\n🎭 MOVIES BY GENRE:")
            print("-" * 30)
            
            action_movies = await db.execute(
                select(Movie.title, Movie.vote_average)
                .where(Movie.genre_ids.like('%Action%'))
                .order_by(Movie.vote_average.desc())
                .limit(5)
            )
            
            print("Top Action Movies:")
            for title, rating in action_movies:
                print(f"  • {title}: {rating}/10")
            
            # Example 4: Custom SQL query
            print(f"\n🔧 CUSTOM SQL QUERY:")
            print("-" * 30)
            
            custom_query = await db.execute(
                text("""
                    SELECT m.title, AVG(r.rating) as avg_rating, COUNT(r.id) as rating_count
                    FROM movies m
                    LEFT JOIN ratings r ON m.id = r.movie_id
                    GROUP BY m.id, m.title
                    HAVING COUNT(r.id) > 0
                    ORDER BY avg_rating DESC
                    LIMIT 5
                """)
            )
            
            print("Highest Rated Movies (with ratings):")
            for title, avg_rating, count in custom_query:
                print(f"  • {title}: {avg_rating:.1f}/5 ({count} ratings)")
            
            # ADD YOUR CUSTOM QUERIES HERE:
            print(f"\n✏️  ADD YOUR QUERIES BELOW THIS LINE:")
            print("-" * 50)
            
            # Example: Find movies similar to ones you rated highly
            high_rated_genres = await db.execute(
                select(Movie.genre_ids)
                .join(Rating, Movie.id == Rating.movie_id)
                .where(Rating.user_id == 1)  # Your user ID
                .where(Rating.rating >= 4.5)
            )
            
            print("Genres from your high-rated movies:")
            for genre_ids, in high_rated_genres:
                if genre_ids:
                    print(f"  • {genre_ids}")
        
        print("\n" + "=" * 60)
        print("✅ Query execution completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Starting SQLAlchemy Query Runner...")
    print("💡 Edit this file to add your own queries!")
    print()
    
    success = asyncio.run(run_queries())
    if not success:
        sys.exit(1)
