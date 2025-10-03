import httpx
from typing import List, Dict, Optional
from .config import settings


class OMDbService:
    def __init__(self):
        self.api_key = settings.omdb_api_key
        self.base_url = settings.omdb_base_url
        
    async def search_movies(self, query: str, page: int = 1) -> Dict:
        """Search for movies using OMDb API."""
        if not self.api_key:
            return self._get_fallback_search_results(query, page)

        try:
            params = {
                "apikey": self.api_key,
                "s": query,
                "type": "movie",
                "page": page
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()

                if data.get("Response") == "True":
                    # Convert OMDb format to our expected format
                    movies = []
                    for movie in data.get("Search", []):
                        # Get detailed info for each movie
                        detailed_movie = await self.get_movie_details(movie["imdbID"])
                        if detailed_movie:
                            movies.append(detailed_movie)

                    return {
                        "page": page,
                        "results": movies,
                        "total_pages": int(data.get("totalResults", 0)) // 10 + 1,
                        "total_results": int(data.get("totalResults", 0))
                    }
                else:
                    return self._get_fallback_search_results(query, page)

        except Exception as e:
            print(f"OMDb API error: {e}")
            return self._get_fallback_search_results(query, page)
    
    async def get_popular_movies(self, page: int = 1) -> Dict:
        """Get popular movies from OMDb (using predefined popular movie titles)."""
        if not self.api_key:
            return self._get_fallback_popular_movies(page)

        try:
            # OMDb doesn't have a "popular" endpoint, so we'll search for well-known movies
            popular_titles = [
                "The Shawshank Redemption", "The Godfather", "The Dark Knight",
                "Pulp Fiction", "Forrest Gump", "Inception", "Fight Club",
                "The Matrix", "Goodfellas", "The Lord of the Rings"
            ]

            movies = []
            for title in popular_titles[:10]:  # Limit to 10 movies per page
                try:
                    movie_details = await self.get_movie_details_by_title(title)
                    if movie_details:
                        movies.append(movie_details)
                except:
                    continue

            return {
                "page": page,
                "results": movies,
                "total_pages": 1,
                "total_results": len(movies)
            }

        except Exception as e:
            print(f"OMDb API error: {e}")
            return self._get_fallback_popular_movies(page)
    
    async def get_movie_details(self, imdb_id: str) -> Optional[Dict]:
        """Get detailed information about a specific movie by IMDb ID."""
        if not self.api_key:
            return None

        try:
            params = {
                "apikey": self.api_key,
                "i": imdb_id,
                "plot": "full"
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()

                if data.get("Response") == "True":
                    return self.format_omdb_movie_data(data)
                return None
        except Exception as e:
            print(f"OMDb API error getting movie details: {e}")
            return None

    async def get_movie_details_by_title(self, title: str) -> Optional[Dict]:
        """Get detailed information about a specific movie by title."""
        if not self.api_key:
            return None

        try:
            params = {
                "apikey": self.api_key,
                "t": title,
                "plot": "full"
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()

                if data.get("Response") == "True":
                    return self.format_omdb_movie_data(data)
                return None
        except Exception as e:
            print(f"OMDb API error getting movie by title: {e}")
            return None
    
    def get_full_poster_url(self, poster_url: Optional[str]) -> Optional[str]:
        """Get full URL for movie poster (OMDb provides full URLs)."""
        return poster_url if poster_url and poster_url != "N/A" else None
    
    def format_omdb_movie_data(self, omdb_movie: Dict) -> Dict:
        """Format OMDb movie data for our database."""
        # Convert IMDb rating to numeric (OMDb uses IMDb ratings)
        imdb_rating = omdb_movie.get("imdbRating", "N/A")
        try:
            vote_average = float(imdb_rating) if imdb_rating != "N/A" else 0.0
        except (ValueError, TypeError):
            vote_average = 0.0

        # Convert IMDb votes to numeric
        imdb_votes = omdb_movie.get("imdbVotes", "N/A")
        try:
            vote_count = int(imdb_votes.replace(",", "")) if imdb_votes != "N/A" else 0
        except (ValueError, TypeError):
            vote_count = 0

        # Use IMDb ID as our movie ID (remove 'tt' prefix for numeric ID)
        imdb_id = omdb_movie.get("imdbID", "")
        numeric_id = int(imdb_id.replace("tt", "")) if imdb_id.startswith("tt") else hash(imdb_id) % 1000000

        return {
            "tmdb_id": numeric_id,  # Using IMDb ID converted to numeric
            "title": omdb_movie.get("Title", ""),
            "overview": omdb_movie.get("Plot", ""),
            "release_date": omdb_movie.get("Released", ""),
            "poster_path": omdb_movie.get("Poster", ""),
            "backdrop_path": omdb_movie.get("Poster", ""),  # OMDb doesn't have backdrop, use poster
            "vote_average": vote_average,
            "vote_count": vote_count,
            "popularity": vote_average * 10,  # Approximate popularity from rating
            "genre_ids": omdb_movie.get("Genre", "").replace(", ", ","),
            "original_language": "en",  # OMDb is primarily English movies
            "adult": "false"
        }

    def _get_fallback_popular_movies(self, page: int = 1) -> Dict:
        """Fallback popular movies when TMDB API is not available."""
        sample_movies = [
            {
                "id": 550,
                "title": "Fight Club",
                "overview": "A ticking-time-bomb insomniac and a slippery soap salesman channel primal male aggression into a shocking new form of therapy.",
                "release_date": "1999-10-15",
                "poster_path": "https://image.tmdb.org/t/p/w500/pB8BM7pdSp6B6Ih7QZ4DrQ3PmJK.jpg",
                "backdrop_path": "https://image.tmdb.org/t/p/w500/52AfXWuXCHn3UjD17rBruA9f5qb.jpg",
                "vote_average": 8.4,
                "vote_count": 26280,
                "popularity": 61.416,
                "genre_ids": [18, 53],
                "original_language": "en",
                "adult": False
            },
            {
                "id": 155,
                "title": "The Dark Knight",
                "overview": "Batman raises the stakes in his war on crime with the help of Lt. Jim Gordon and District Attorney Harvey Dent.",
                "release_date": "2008-07-18",
                "poster_path": "https://image.tmdb.org/t/p/w500/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
                "backdrop_path": "https://image.tmdb.org/t/p/w500/dqK9Hag1054tghRQSqLSfrkvQnA.jpg",
                "vote_average": 8.5,
                "vote_count": 32000,
                "popularity": 123.456,
                "genre_ids": [28, 80, 18],
                "original_language": "en",
                "adult": False
            },
            {
                "id": 13,
                "title": "Forrest Gump",
                "overview": "A man with a low IQ has accomplished great things in his life and been present during significant historic events.",
                "release_date": "1994-06-23",
                "poster_path": "https://image.tmdb.org/t/p/w500/arw2vcBveWOVZr6pxd9XTd1TdQa.jpg",
                "backdrop_path": "https://image.tmdb.org/t/p/w500/3h1JZGDhZ8nzxdgvkxha0qBqi05.jpg",
                "vote_average": 8.5,
                "vote_count": 25000,
                "popularity": 85.123,
                "genre_ids": [35, 18, 10749],
                "original_language": "en",
                "adult": False
            },
            {
                "id": 278,
                "title": "The Shawshank Redemption",
                "overview": "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.",
                "release_date": "1994-09-23",
                "poster_path": "https://image.tmdb.org/t/p/w500/q6y0Go1tsGEsmtFryDOJo3dEmqu.jpg",
                "backdrop_path": "https://image.tmdb.org/t/p/w500/kXfqcdQKsToO0OUXHcrrNCHDBzO.jpg",
                "vote_average": 8.7,
                "vote_count": 24000,
                "popularity": 95.789,
                "genre_ids": [18, 80],
                "original_language": "en",
                "adult": False
            },
            {
                "id": 238,
                "title": "The Godfather",
                "overview": "The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.",
                "release_date": "1972-03-14",
                "poster_path": "https://image.tmdb.org/t/p/w500/3bhkrj58Vtu7enYsRolD1fZdja1.jpg",
                "backdrop_path": "https://image.tmdb.org/t/p/w500/tmU7GeKVybMWFButWEGl2M4GeiP.jpg",
                "vote_average": 8.7,
                "vote_count": 18000,
                "popularity": 78.456,
                "genre_ids": [18, 80],
                "original_language": "en",
                "adult": False
            }
        ]

        return {
            "page": page,
            "results": sample_movies,
            "total_pages": 1,
            "total_results": len(sample_movies)
        }

    def _get_fallback_search_results(self, query: str, page: int = 1) -> Dict:
        """Fallback search results when TMDB API is not available."""
        # Filter sample movies based on query
        sample_movies = self._get_fallback_popular_movies(page)["results"]

        if query:
            filtered_movies = [
                movie for movie in sample_movies
                if query.lower() in movie["title"].lower() or query.lower() in movie["overview"].lower()
            ]
        else:
            filtered_movies = sample_movies

        return {
            "page": page,
            "results": filtered_movies,
            "total_pages": 1,
            "total_results": len(filtered_movies)
        }


# Global instance
omdb_service = OMDbService()

# Keep backward compatibility
tmdb_service = omdb_service
