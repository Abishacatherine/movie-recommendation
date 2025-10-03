import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite+aiosqlite:///./movie_recommendation.db"

    # JWT Settings
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # OMDb API
    omdb_api_key: Optional[str] = Field(default=None, env="OMDB_API_KEY")
    omdb_base_url: str = Field(default="http://www.omdbapi.com/", env="OMDB_BASE_URL")

    # Application
    app_name: str = "Movie Recommendation System"
    debug: bool = True

    class Config:
        env_file = ".env"


settings = Settings()