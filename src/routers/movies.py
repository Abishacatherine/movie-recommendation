from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List

from ..database import get_db
from ..models import Movie, Rating, User
from ..schemas import (
    MovieResponse, MovieList, MovieSearch, RatingCreate,
    RatingResponse, RatingUpdate, RecommendationResponse
)
from ..auth import get_current_active_user, get_current_user_optional
from ..tmdb_service import omdb_service as movie_service
from ..recommendation_engine import recommendation_engine

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("/search", response_model=MovieList)
async def search_movies(
    request: Request,
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """Search for movies using TMDB API."""
    try:
        # Get current user if authenticated
        current_user = await get_current_user_optional(request, db)

        # Search movies from OMDb
        omdb_results = await movie_service.search_movies(query, page)

        # Process and save movies to database
        movies = []
        for omdb_movie in omdb_results.get("results", []):
            # Check if movie already exists in database
            result = await db.execute(
                select(Movie).where(Movie.tmdb_id == omdb_movie["tmdb_id"])
            )
            movie = result.scalar_one_or_none()

            if not movie:
                # Create new movie record
                movie = Movie(**omdb_movie)
                db.add(movie)
                await db.commit()
                await db.refresh(movie)

            # Get user rating if authenticated
            user_rating = None
            if current_user:
                rating_result = await db.execute(
                    select(Rating).where(
                        Rating.user_id == current_user.id,
                        Rating.movie_id == movie.id
                    )
                )
                rating = rating_result.scalar_one_or_none()
                if rating:
                    user_rating = rating.rating

            # Get average rating
            avg_result = await db.execute(
                select(func.avg(Rating.rating)).where(Rating.movie_id == movie.id)
            )
            average_rating = avg_result.scalar()

            # Create response
            movie_response = MovieResponse(
                **movie.__dict__,
                user_rating=user_rating,
                average_rating=average_rating
            )
            movies.append(movie_response)

        return MovieList(
            movies=movies,
            total_pages=omdb_results.get("total_pages", 1),
            current_page=page,
            total_results=omdb_results.get("total_results", 0)
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching movies: {str(e)}"
        )


@router.get("/popular", response_model=MovieList)
async def get_popular_movies(
    request: Request,
    page: int = Query(1, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """Get popular movies from TMDB."""
    try:
        # Get current user if authenticated
        current_user = await get_current_user_optional(request, db)

        # Get popular movies from OMDb
        omdb_results = await movie_service.get_popular_movies(page)

        # Process similar to search_movies
        movies = []
        for omdb_movie in omdb_results.get("results", []):
            # Check if movie already exists in database
            result = await db.execute(
                select(Movie).where(Movie.tmdb_id == omdb_movie["tmdb_id"])
            )
            movie = result.scalar_one_or_none()

            if not movie:
                # Create new movie record
                movie = Movie(**omdb_movie)
                db.add(movie)
                await db.commit()
                await db.refresh(movie)

            # Get user rating if authenticated
            user_rating = None
            if current_user:
                rating_result = await db.execute(
                    select(Rating).where(
                        Rating.user_id == current_user.id,
                        Rating.movie_id == movie.id
                    )
                )
                rating = rating_result.scalar_one_or_none()
                if rating:
                    user_rating = rating.rating

            # Get average rating
            avg_result = await db.execute(
                select(func.avg(Rating.rating)).where(Rating.movie_id == movie.id)
            )
            average_rating = avg_result.scalar()

            # Create response
            movie_response = MovieResponse(
                **movie.__dict__,
                user_rating=user_rating,
                average_rating=average_rating
            )
            movies.append(movie_response)

        return MovieList(
            movies=movies,
            total_pages=omdb_results.get("total_pages", 1),
            current_page=page,
            total_results=omdb_results.get("total_results", 0)
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching popular movies: {str(e)}"
        )


@router.post("/rate", response_model=RatingResponse)
async def rate_movie(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Rate a movie."""
    # Check if movie exists
    movie_result = await db.execute(
        select(Movie).where(Movie.id == rating_data.movie_id)
    )
    movie = movie_result.scalar_one_or_none()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )

    # Check if user already rated this movie
    existing_rating_result = await db.execute(
        select(Rating).where(
            Rating.user_id == current_user.id,
            Rating.movie_id == rating_data.movie_id
        )
    )
    existing_rating = existing_rating_result.scalar_one_or_none()

    if existing_rating:
        # Update existing rating
        existing_rating.rating = rating_data.rating
        await db.commit()
        await db.refresh(existing_rating)
        return existing_rating
    else:
        # Create new rating
        new_rating = Rating(
            user_id=current_user.id,
            movie_id=rating_data.movie_id,
            rating=rating_data.rating
        )
        db.add(new_rating)
        await db.commit()
        await db.refresh(new_rating)
        return new_rating


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(
    movie_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific movie by ID."""
    # Get current user if authenticated
    current_user = await get_current_user_optional(request, db)

    # Get movie from database
    result = await db.execute(select(Movie).where(Movie.id == movie_id))
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )

    # Get user rating if authenticated
    user_rating = None
    if current_user:
        rating_result = await db.execute(
            select(Rating).where(
                Rating.user_id == current_user.id,
                Rating.movie_id == movie.id
            )
        )
        rating = rating_result.scalar_one_or_none()
        if rating:
            user_rating = rating.rating

    # Get average rating
    avg_result = await db.execute(
        select(func.avg(Rating.rating)).where(Rating.movie_id == movie.id)
    )
    average_rating = avg_result.scalar()

    return MovieResponse(
        **movie.__dict__,
        user_rating=user_rating,
        average_rating=average_rating
    )


@router.get("/recommendations/user", response_model=RecommendationResponse)
async def get_user_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get personalized movie recommendations for the current user."""
    try:
        recommendations = await recommendation_engine.get_recommendations_for_user(
            db, current_user.id, limit
        )

        movies = []
        similarity_scores = []

        for rec in recommendations:
            movie = rec["movie"]
            score = rec["similarity_score"]

            # Get user rating if exists
            rating_result = await db.execute(
                select(Rating).where(
                    Rating.user_id == current_user.id,
                    Rating.movie_id == movie.id
                )
            )
            rating = rating_result.scalar_one_or_none()
            user_rating = rating.rating if rating else None

            # Get average rating
            avg_result = await db.execute(
                select(func.avg(Rating.rating)).where(Rating.movie_id == movie.id)
            )
            average_rating = avg_result.scalar()

            movie_response = MovieResponse(
                **movie.__dict__,
                user_rating=user_rating,
                average_rating=average_rating
            )
            movies.append(movie_response)
            similarity_scores.append(score)

        return RecommendationResponse(
            movies=movies,
            recommendation_type="user_based",
            similarity_scores=similarity_scores
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendations: {str(e)}"
        )


@router.get("/recommendations/movie/{movie_id}", response_model=RecommendationResponse)
async def get_movie_recommendations(
    movie_id: int,
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """Get movie recommendations based on a specific movie."""
    try:
        # Get current user if authenticated
        current_user = await get_current_user_optional(request, db)

        # Check if movie exists
        movie_result = await db.execute(select(Movie).where(Movie.id == movie_id))
        if not movie_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Movie not found"
            )

        recommendations = await recommendation_engine.get_recommendations_for_movie(
            db, movie_id, limit
        )

        movies = []
        similarity_scores = []

        for rec in recommendations:
            movie = rec["movie"]
            score = rec["similarity_score"]

            # Get user rating if authenticated
            user_rating = None
            if current_user:
                rating_result = await db.execute(
                    select(Rating).where(
                        Rating.user_id == current_user.id,
                        Rating.movie_id == movie.id
                    )
                )
                rating = rating_result.scalar_one_or_none()
                user_rating = rating.rating if rating else None

            # Get average rating
            avg_result = await db.execute(
                select(func.avg(Rating.rating)).where(Rating.movie_id == movie.id)
            )
            average_rating = avg_result.scalar()

            movie_response = MovieResponse(
                **movie.__dict__,
                user_rating=user_rating,
                average_rating=average_rating
            )
            movies.append(movie_response)
            similarity_scores.append(score)

        return RecommendationResponse(
            movies=movies,
            recommendation_type="item_based",
            similarity_scores=similarity_scores
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating movie recommendations: {str(e)}"
        )