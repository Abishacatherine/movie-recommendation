from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MovieBase(BaseModel):
    tmdb_id: int
    title: str
    overview: Optional[str] = None
    release_date: Optional[str] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    vote_average: Optional[float] = 0.0
    vote_count: Optional[int] = 0
    popularity: Optional[float] = 0.0
    genre_ids: Optional[str] = None
    original_language: Optional[str] = None
    adult: Optional[str] = "false"


class MovieCreate(MovieBase):
    pass


class MovieResponse(MovieBase):
    id: int
    created_at: datetime
    user_rating: Optional[float] = None  # Current user's rating
    average_rating: Optional[float] = None  # Average rating from all users

    class Config:
        from_attributes = True


class MovieSearch(BaseModel):
    query: str = Field(..., min_length=1, max_length=100)
    page: Optional[int] = Field(1, ge=1, le=1000)


class MovieList(BaseModel):
    movies: List[MovieResponse]
    total_pages: int
    current_page: int
    total_results: int


class RatingBase(BaseModel):
    rating: float = Field(..., ge=1.0, le=5.0)


class RatingCreate(RatingBase):
    movie_id: int


class RatingUpdate(RatingBase):
    pass


class RatingResponse(RatingBase):
    id: int
    user_id: int
    movie_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationRequest(BaseModel):
    user_id: Optional[int] = None
    movie_id: Optional[int] = None
    limit: Optional[int] = Field(10, ge=1, le=50)


class RecommendationResponse(BaseModel):
    movies: List[MovieResponse]
    recommendation_type: str  # "user_based" or "item_based"
    similarity_scores: Optional[List[float]] = None