#!/usr/bin/env python3
"""
Script to view the movie recommendation database contents.
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def view_database():
    """View database contents."""
    try:
        from src.database import AsyncSessionLocal
        from src.models import User, Movie, Rating
        from sqlalchemy import select, func
        
        print("=" * 60)
        print("MOVIE RECOMMENDATION DATABASE VIEWER")
        print("=" * 60)
        
        async with AsyncSessionLocal() as session:
            # View Users
            print("\n📋 USERS TABLE:")
            print("-" * 40)
            users_result = await session.execute(select(User))
            users = users_result.scalars().all()
            
            if users:
                print(f"{'ID':<5} {'Username':<15} {'Email':<25} {'Active':<8} {'Created'}")
                print("-" * 70)
                for user in users:
                    created = user.created_at.strftime("%Y-%m-%d") if user.created_at else "N/A"
                    print(f"{user.id:<5} {user.username:<15} {user.email:<25} {user.is_active:<8} {created}")
            else:
                print("No users found.")
            
            # View Movies
            print("\n🎬 MOVIES TABLE:")
            print("-" * 40)
            movies_result = await session.execute(select(Movie))
            movies = movies_result.scalars().all()
            
            if movies:
                print(f"{'ID':<5} {'TMDB ID':<10} {'Title':<30} {'Release':<12} {'Rating'}")
                print("-" * 70)
                for movie in movies[:10]:  # Show first 10 movies
                    title = movie.title[:27] + "..." if len(movie.title) > 30 else movie.title
                    release = movie.release_date[:10] if movie.release_date else "N/A"
                    rating = f"{movie.vote_average:.1f}" if movie.vote_average else "N/A"
                    print(f"{movie.id:<5} {movie.tmdb_id:<10} {title:<30} {release:<12} {rating}")
                
                if len(movies) > 10:
                    print(f"... and {len(movies) - 10} more movies")
            else:
                print("No movies found.")
            
            # View Ratings
            print("\n⭐ RATINGS TABLE:")
            print("-" * 40)
            ratings_result = await session.execute(
                select(Rating, User.username, Movie.title)
                .join(User, Rating.user_id == User.id)
                .join(Movie, Rating.movie_id == Movie.id)
            )
            ratings = ratings_result.all()
            
            if ratings:
                print(f"{'ID':<5} {'User':<15} {'Movie':<25} {'Rating':<8} {'Date'}")
                print("-" * 70)
                for rating, username, movie_title in ratings:
                    movie_short = movie_title[:22] + "..." if len(movie_title) > 25 else movie_title
                    date = rating.created_at.strftime("%Y-%m-%d") if rating.created_at else "N/A"
                    print(f"{rating.id:<5} {username:<15} {movie_short:<25} {rating.rating:<8} {date}")
            else:
                print("No ratings found.")
            
            # Database Statistics
            print("\n📊 DATABASE STATISTICS:")
            print("-" * 40)
            
            # Count users
            users_count = await session.execute(select(func.count(User.id)))
            users_total = users_count.scalar()
            
            # Count movies
            movies_count = await session.execute(select(func.count(Movie.id)))
            movies_total = movies_count.scalar()
            
            # Count ratings
            ratings_count = await session.execute(select(func.count(Rating.id)))
            ratings_total = ratings_count.scalar()
            
            # Average rating
            avg_rating_result = await session.execute(select(func.avg(Rating.rating)))
            avg_rating = avg_rating_result.scalar()
            
            print(f"Total Users: {users_total}")
            print(f"Total Movies: {movies_total}")
            print(f"Total Ratings: {ratings_total}")
            print(f"Average Rating: {avg_rating:.2f}" if avg_rating else "Average Rating: N/A")
            
            # Most active user
            if ratings_total > 0:
                most_active_result = await session.execute(
                    select(User.username, func.count(Rating.id).label('rating_count'))
                    .join(Rating, User.id == Rating.user_id)
                    .group_by(User.id)
                    .order_by(func.count(Rating.id).desc())
                    .limit(1)
                )
                most_active = most_active_result.first()
                if most_active:
                    print(f"Most Active User: {most_active[0]} ({most_active[1]} ratings)")
            
            # Most rated movie
            if ratings_total > 0:
                most_rated_result = await session.execute(
                    select(Movie.title, func.count(Rating.id).label('rating_count'))
                    .join(Rating, Movie.id == Rating.movie_id)
                    .group_by(Movie.id)
                    .order_by(func.count(Rating.id).desc())
                    .limit(1)
                )
                most_rated = most_rated_result.first()
                if most_rated:
                    print(f"Most Rated Movie: {most_rated[0]} ({most_rated[1]} ratings)")
        
        print("\n" + "=" * 60)
        print("Database viewing complete!")
        
    except Exception as e:
        print(f"Error viewing database: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(view_database())
    if not success:
        sys.exit(1)
