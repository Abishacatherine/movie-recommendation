# Movie Recommendation System

A comprehensive movie recommendation web application built with FastAPI, SQLAlchemy, and Machine Learning. The system provides personalized movie recommendations using collaborative filtering and integrates with The Movie Database (TMDB) API for movie data.

## 🎬 Features

### Core Functionality
- **User Authentication**: Secure user registration and login with JWT tokens
- **Movie Search**: Search movies by title or genre using TMDB API
- **Movie Rating**: Rate movies on a 1-5 scale
- **Personalized Recommendations**: Get movie recommendations based on your ratings and preferences
- **Collaborative Filtering**: Uses user-based and item-based collaborative filtering algorithms
- **Responsive Design**: Mobile-friendly interface with Bootstrap

### Technical Features
- **FastAPI Backend**: Modern, fast web framework with automatic API documentation
- **Async Database Operations**: SQLAlchemy with async support for better performance
- **Pydantic Models**: Type validation and serialization
- **Machine Learning**: Scikit-learn for recommendation algorithms
- **TMDB Integration**: Real-time movie data from The Movie Database
- **SQLite Database**: Lightweight database for development

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd movie_recom
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   - Copy `.env` file and update the values:
   ```bash
   # TMDB API Configuration (Optional but recommended)
   TMDB_API_KEY=your_tmdb_api_key_here
   
   # JWT Configuration
   SECRET_KEY=your-super-secret-key-change-in-production
   ```

4. **Get TMDB API Key (Optional)**
   - Visit [TMDB API](https://www.themoviedb.org/settings/api)
   - Create an account and get your API key
   - Add it to the `.env` file

5. **Run the application**
   ```bash
   python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Open in browser**
   - Navigate to `http://localhost:8000`
   - The application will automatically create the database tables

## 📁 Project Structure

```
movie_recom/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection and session management
│   ├── auth.py              # Authentication utilities
│   ├── tmdb_service.py      # TMDB API integration
│   ├── recommendation_engine.py  # ML recommendation algorithms
│   ├── models/              # SQLAlchemy database models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── movie.py
│   ├── schemas/             # Pydantic models for API validation
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── movie.py
│   ├── routers/             # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── movies.py
│   ├── templates/           # Jinja2 HTML templates
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── login.html
│   │   └── signup.html
│   └── static/              # Static assets
│       ├── css/
│       │   └── style.css
│       ├── js/
│       │   ├── main.js
│       │   ├── auth.js
│       │   └── movies.js
│       └── images/
├── requirements.txt         # Python dependencies
├── .env                    # Environment variables
├── test_app.py            # Test suite
└── README.md              # This file
```

## 🔧 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user info

### Movies
- `GET /movies/search` - Search movies
- `GET /movies/popular` - Get popular movies
- `GET /movies/{movie_id}` - Get movie details
- `POST /movies/rate` - Rate a movie
- `GET /movies/recommendations/user` - Get user-based recommendations
- `GET /movies/recommendations/movie/{movie_id}` - Get item-based recommendations

### Web Pages
- `GET /` - Home page
- `GET /login` - Login page
- `GET /signup` - Signup page

## 🤖 Machine Learning

The recommendation system uses two main approaches:

### 1. Collaborative Filtering
- **User-Based**: Finds users with similar preferences and recommends movies they liked
- **Item-Based**: Recommends movies similar to ones the user has rated highly
- Uses cosine similarity to calculate relationships

### 2. Content-Based Filtering
- Fallback method using movie genres and descriptions
- Uses TF-IDF vectorization for content similarity

### Algorithm Flow
1. **Data Collection**: User ratings are collected and stored
2. **Matrix Creation**: User-item rating matrix is built
3. **Similarity Calculation**: Cosine similarity between users/items
4. **Recommendation Generation**: Top-N recommendations based on similarity scores
5. **Fallback**: Popular movies for new users or content-based for sparse data

## 🎨 Frontend Features

- **Responsive Design**: Works on desktop, tablet, and mobile
- **Interactive Rating**: Star-based rating system
- **Real-time Search**: Dynamic movie search with TMDB integration
- **User Authentication**: Secure login/signup forms
- **Movie Cards**: Beautiful movie poster displays
- **Recommendation Engine**: One-click personalized recommendations

## 🧪 Testing

Run the test suite to verify everything is working:

```bash
python test_app.py
```

The test suite checks:
- Module imports
- Database connectivity
- Authentication functions
- TMDB API integration
- Recommendation engine

## 🔒 Security Features

- **Password Hashing**: Bcrypt for secure password storage
- **JWT Tokens**: Secure authentication with expiration
- **Input Validation**: Pydantic models for API validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents SQL injection

## 📊 Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email address
- `hashed_password`: Bcrypt hashed password
- `is_active`: Account status
- `created_at`, `updated_at`: Timestamps

### Movies Table
- `id`: Primary key
- `tmdb_id`: TMDB movie ID
- `title`: Movie title
- `overview`: Movie description
- `release_date`: Release date
- `poster_path`: Poster image path
- `vote_average`: TMDB rating
- `genre_ids`: Comma-separated genre IDs

### Ratings Table
- `id`: Primary key
- `user_id`: Foreign key to users
- `movie_id`: Foreign key to movies
- `rating`: User rating (1-5 scale)
- `created_at`, `updated_at`: Timestamps

## 🚀 Deployment

For production deployment:

1. **Environment Variables**: Update `.env` with production values
2. **Database**: Consider PostgreSQL for production
3. **Security**: Use strong secret keys and HTTPS
4. **Scaling**: Consider Redis for caching and session storage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if needed
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **TMDB**: Movie data provided by The Movie Database
- **FastAPI**: Modern web framework
- **Scikit-learn**: Machine learning algorithms
- **Bootstrap**: Frontend styling

---

**Happy movie watching! 🍿**
