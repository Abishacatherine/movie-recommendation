import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import List, Dict, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from .models import Movie, Rating, User


class RecommendationEngine:
    def __init__(self):
        self.user_item_matrix = None
        self.movie_similarity_matrix = None
        self.user_similarity_matrix = None
        self.movies_df = None
        self.ratings_df = None
        
    async def load_data(self, db: AsyncSession):
        
        # Load ratings
        ratings_result = await db.execute(
            select(Rating.user_id, Rating.movie_id, Rating.rating)
        )
        ratings_data = ratings_result.fetchall()
        
        if not ratings_data:
            self.ratings_df = pd.DataFrame(columns=['user_id', 'movie_id', 'rating'])
            return
            
        self.ratings_df = pd.DataFrame(ratings_data, columns=['user_id', 'movie_id', 'rating'])
        
        # Load movies
        movies_result = await db.execute(
            select(Movie.id, Movie.title, Movie.genre_ids, Movie.overview)
        )
        movies_data = movies_result.fetchall()
        self.movies_df = pd.DataFrame(movies_data, columns=['id', 'title', 'genre_ids', 'overview'])
        
        # Create user-item matrix
        self.user_item_matrix = self.ratings_df.pivot(
            index='user_id', 
            columns='movie_id', 
            values='rating'
        ).fillna(0)
        
    def calculate_movie_similarity(self):
        """Calculate movie-to-movie similarity using collaborative filtering."""
        if self.user_item_matrix is None or self.user_item_matrix.empty:
            return
            
        # Transpose to get movie-user matrix
        movie_user_matrix = self.user_item_matrix.T
        
        # Calculate cosine similarity between movies
        self.movie_similarity_matrix = cosine_similarity(movie_user_matrix)
        
    def calculate_user_similarity(self):
        """Calculate user-to-user similarity."""
        if self.user_item_matrix is None or self.user_item_matrix.empty:
            return
            
        # Calculate cosine similarity between users
        self.user_similarity_matrix = cosine_similarity(self.user_item_matrix)
        
    def get_content_based_similarity(self):
        """Calculate content-based similarity using movie genres and overview."""
        if self.movies_df is None or self.movies_df.empty:
            return None
            
        # Combine genre_ids and overview for content features
        content_features = []
        for _, movie in self.movies_df.iterrows():
            genres = movie['genre_ids'] if movie['genre_ids'] else ""
            overview = movie['overview'] if movie['overview'] else ""
            content_features.append(f"{genres} {overview}")
        
        # Use TF-IDF to vectorize content features
        tfidf = TfidfVectorizer(stop_words='english', max_features=1000)
        tfidf_matrix = tfidf.fit_transform(content_features)
        
        # Calculate cosine similarity
        content_similarity = cosine_similarity(tfidf_matrix)
        return content_similarity
        
    def get_item_based_recommendations(self, movie_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """Get recommendations based on item-item collaborative filtering."""
        if self.movie_similarity_matrix is None:
            return []
            
        # Find movie index in the matrix
        movie_indices = list(self.user_item_matrix.columns)
        if movie_id not in movie_indices:
            return []
            
        movie_idx = movie_indices.index(movie_id)
        
        # Get similarity scores for this movie
        similarity_scores = list(enumerate(self.movie_similarity_matrix[movie_idx]))
        
        # Sort by similarity score (descending)
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
        
        # Get top N similar movies (excluding the movie itself)
        recommendations = []
        for i, score in similarity_scores[1:n_recommendations+1]:
            recommended_movie_id = movie_indices[i]
            recommendations.append((recommended_movie_id, score))
            
        return recommendations
        
    def get_user_based_recommendations(self, user_id: int, n_recommendations: int = 10) -> List[Tuple[int, float]]:
        """Get recommendations based on user-user collaborative filtering."""
        if self.user_similarity_matrix is None or user_id not in self.user_item_matrix.index:
            return []
            
        user_indices = list(self.user_item_matrix.index)
        user_idx = user_indices.index(user_id)
        
        # Get similarity scores for this user
        user_similarities = self.user_similarity_matrix[user_idx]
        
        # Get movies not rated by the user
        user_ratings = self.user_item_matrix.loc[user_id]
        unrated_movies = user_ratings[user_ratings == 0].index.tolist()
        
        # Calculate predicted ratings for unrated movies
        movie_scores = []
        for movie_id in unrated_movies:
            if movie_id in self.user_item_matrix.columns:
                # Get ratings for this movie from all users
                movie_ratings = self.user_item_matrix[movie_id]
                
                # Calculate weighted average rating
                numerator = sum(user_similarities[i] * movie_ratings.iloc[i] 
                              for i in range(len(user_similarities)) 
                              if movie_ratings.iloc[i] > 0)
                denominator = sum(abs(user_similarities[i]) 
                                for i in range(len(user_similarities)) 
                                if movie_ratings.iloc[i] > 0)
                
                if denominator > 0:
                    predicted_rating = numerator / denominator
                    movie_scores.append((movie_id, predicted_rating))
        
        # Sort by predicted rating (descending)
        movie_scores = sorted(movie_scores, key=lambda x: x[1], reverse=True)
        
        return movie_scores[:n_recommendations]

    async def get_content_based_recommendations(
        self,
        db: AsyncSession,
        user_id: int,
        user_ratings: List,
        n_recommendations: int = 10
    ) -> List[Dict]:
        """Get content-based recommendations based on user's genre preferences."""
        # Analyze user's genre preferences
        genre_scores = {}
        total_rating = 0

        for rating, movie in user_ratings:
            if movie.genre_ids:
                genres = movie.genre_ids.split(',')
                for genre in genres:
                    genre = genre.strip()
                    if genre:
                        if genre not in genre_scores:
                            genre_scores[genre] = 0
                        # Weight by rating (higher rated movies influence more)
                        genre_scores[genre] += rating.rating
                        total_rating += rating.rating

        # Normalize genre scores
        if total_rating > 0:
            for genre in genre_scores:
                genre_scores[genre] = genre_scores[genre] / total_rating

        print(f"User's genre preferences: {genre_scores}")

        # Get user's rated movie IDs to exclude
        user_rated_movie_ids = {rating.movie_id for rating, movie in user_ratings}

        # Find movies that match user's preferred genres
        all_movies_result = await db.execute(
            select(Movie).where(Movie.id.notin_(user_rated_movie_ids))
        )
        all_movies = all_movies_result.scalars().all()

        movie_scores = []
        for movie in all_movies:
            if movie.genre_ids:
                genres = movie.genre_ids.split(',')
                movie_score = 0
                genre_matches = 0

                for genre in genres:
                    genre = genre.strip()
                    if genre in genre_scores:
                        movie_score += genre_scores[genre]
                        genre_matches += 1

                if genre_matches > 0:
                    # Boost score based on movie rating and genre match percentage
                    movie_score = movie_score * (movie.vote_average / 10.0) * (genre_matches / len(genres))
                    movie_scores.append({
                        "movie": movie,
                        "similarity_score": movie_score
                    })

        # Sort by similarity score and return top recommendations
        movie_scores.sort(key=lambda x: x["similarity_score"], reverse=True)
        return movie_scores[:n_recommendations]

    async def get_recommendations_for_user(
        self, 
        db: AsyncSession, 
        user_id: int, 
        n_recommendations: int = 10
    ) -> List[Dict]:
        """Get personalized recommendations for a user using content-based filtering."""
        # Get user's ratings to understand their preferences
        user_ratings_result = await db.execute(
            select(Rating, Movie)
            .join(Movie, Rating.movie_id == Movie.id)
            .where(Rating.user_id == user_id)
            .order_by(Rating.rating.desc())
        )
        user_ratings = user_ratings_result.fetchall()

        if not user_ratings:
            # If user has no ratings, return popular movies
            return await self.get_popular_movies_fallback(db, n_recommendations, user_id)

        # Use content-based recommendations based on user's genre preferences
        recommendations = await self.get_content_based_recommendations(db, user_id, user_ratings, n_recommendations)

        if not recommendations:
            # Fallback to popular movies if no recommendations found
            return await self.get_popular_movies_fallback(db, n_recommendations, user_id)

        return recommendations
        
    async def get_recommendations_for_movie(
        self, 
        db: AsyncSession, 
        movie_id: int, 
        n_recommendations: int = 10
    ) -> List[Dict]:
        """Get recommendations based on a specific movie."""
        await self.load_data(db)
        
        if self.ratings_df.empty:
            # Use content-based similarity as fallback
            return await self.get_movie_based_recommendations(db, movie_id, n_recommendations)
            
        self.calculate_movie_similarity()
        
        # Get item-based recommendations
        recommendations = self.get_item_based_recommendations(movie_id, n_recommendations)
        
        if not recommendations:
            # Fallback to content-based recommendations
            return await self.get_movie_based_recommendations(db, movie_id, n_recommendations)
            
        # Get movie details for recommendations
        movie_details = []
        for rec_movie_id, score in recommendations:
            movie_result = await db.execute(select(Movie).where(Movie.id == rec_movie_id))
            movie = movie_result.scalar_one_or_none()
            if movie:
                movie_details.append({
                    "movie": movie,
                    "similarity_score": score
                })
                
        return movie_details
        
    async def get_popular_movies_fallback(self, db: AsyncSession, n_recommendations: int = 10, user_id: int = None) -> List[Dict]:
        """Fallback to popular movies when no collaborative filtering data is available."""
        # Get user's rated movie IDs to exclude them
        user_rated_movie_ids = set()
        if user_id:
            user_ratings_result = await db.execute(
                select(Rating.movie_id).where(Rating.user_id == user_id)
            )
            user_rated_movie_ids = {row[0] for row in user_ratings_result.fetchall()}

        # First, try to get movies with ratings (excluding user's rated movies)
        rated_movies_query = select(
            Movie,
            func.avg(Rating.rating).label('avg_rating'),
            func.count(Rating.id).label('rating_count')
        ).join(Rating, Movie.id == Rating.movie_id).group_by(Movie.id)

        if user_rated_movie_ids:
            rated_movies_query = rated_movies_query.where(Movie.id.notin_(user_rated_movie_ids))

        rated_movies_query = rated_movies_query.having(func.count(Rating.id) >= 1).order_by(func.avg(Rating.rating).desc()).limit(n_recommendations * 2)  # Get more to ensure variety

        popular_movies_result = await db.execute(rated_movies_query)
        
        rated_movies = popular_movies_result.fetchall()
        movie_details = []

        # Add rated movies (excluding user's own ratings)
        seen_movie_ids = set()
        for movie, avg_rating, rating_count in rated_movies:
            if movie.id not in seen_movie_ids and len(movie_details) < n_recommendations:
                movie_details.append({
                    "movie": movie,
                    "similarity_score": float(avg_rating) / 10.0  # Normalize to 0-1 scale
                })
                seen_movie_ids.add(movie.id)

        # If we need more movies, add high-rated unrated movies
        if len(movie_details) < n_recommendations:
            remaining_needed = n_recommendations - len(movie_details)

            # Get existing movie IDs to exclude
            existing_movie_ids = seen_movie_ids.copy()
            if user_rated_movie_ids:
                existing_movie_ids.update(user_rated_movie_ids)

            # Get high-rated movies that haven't been rated by anyone yet
            unrated_movies_query = select(Movie).where(
                Movie.vote_average >= 0.0  # Include all movies
            )

            if existing_movie_ids:
                unrated_movies_query = unrated_movies_query.where(Movie.id.notin_(existing_movie_ids))

            unrated_movies_query = unrated_movies_query.order_by(Movie.vote_average.desc()).limit(remaining_needed * 2)  # Get more options

            unrated_movies_result = await db.execute(unrated_movies_query)
            unrated_movies = unrated_movies_result.scalars().all()

            for movie in unrated_movies:
                if movie.id not in seen_movie_ids and len(movie_details) < n_recommendations:
                    movie_details.append({
                        "movie": movie,
                        "similarity_score": float(movie.vote_average) / 10.0  # Use IMDb rating as similarity
                    })
                    seen_movie_ids.add(movie.id)

        # Remove duplicates and limit to requested number
        unique_recommendations = []
        seen_movie_ids = set()

        for detail in movie_details:
            movie_id = detail["movie"].id

            if movie_id not in seen_movie_ids and len(unique_recommendations) < n_recommendations:
                unique_recommendations.append(detail)
                seen_movie_ids.add(movie_id)

        return unique_recommendations
        
    async def get_movie_based_recommendations(
        self,
        db: AsyncSession,
        movie_id: int,
        n_recommendations: int = 10
    ) -> List[Dict]:
        """Get content-based recommendations using movie genres and overview."""
        content_similarity = self.get_content_based_similarity()
        if content_similarity is None:
            return []
            
        # Find movie index
        movie_indices = self.movies_df['id'].tolist()
        if movie_id not in movie_indices:
            return []
            
        movie_idx = movie_indices.index(movie_id)
        
        # Get similarity scores
        similarity_scores = list(enumerate(content_similarity[movie_idx]))
        similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
        
        # Get recommendations
        recommendations = []
        for i, score in similarity_scores[1:n_recommendations+1]:
            recommended_movie_id = movie_indices[i]
            movie_result = await db.execute(select(Movie).where(Movie.id == recommended_movie_id))
            movie = movie_result.scalar_one_or_none()
            if movie:
                recommendations.append({
                    "movie": movie,
                    "similarity_score": score
                })
                
        return recommendations


# Global instance
recommendation_engine = RecommendationEngine()
