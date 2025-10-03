#!/usr/bin/env python3
"""
Simple test script to verify the movie recommendation system is working.
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def test_database_connection():
    """Test database connection and table creation."""
    try:
        from src.database import create_tables, AsyncSessionLocal
        from src.models import User, Movie, Rating
        
        print("Testing database connection...")
        await create_tables()
        print("✓ Database tables created successfully")
        
        # Test database session
        async with AsyncSessionLocal() as session:
            print("✓ Database session created successfully")
        
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

async def test_tmdb_service():
    """Test TMDB service (if API key is configured)."""
    try:
        from src.tmdb_service import tmdb_service
        from src.config import settings
        
        if not settings.tmdb_api_key or settings.tmdb_api_key == "your_tmdb_api_key_here":
            print("⚠ TMDB API key not configured - skipping TMDB tests")
            return True
        
        print("Testing TMDB service...")
        
        # Test search
        results = await tmdb_service.search_movies("Inception", 1)
        if results and 'results' in results:
            print(f"✓ TMDB search working - found {len(results['results'])} movies")
        else:
            print("✗ TMDB search failed")
            return False
        
        # Test popular movies
        popular = await tmdb_service.get_popular_movies(1)
        if popular and 'results' in popular:
            print(f"✓ TMDB popular movies working - found {len(popular['results'])} movies")
        else:
            print("✗ TMDB popular movies failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ TMDB service test failed: {e}")
        return False

async def test_recommendation_engine():
    """Test recommendation engine."""
    try:
        from src.recommendation_engine import recommendation_engine
        from src.database import AsyncSessionLocal
        
        print("Testing recommendation engine...")
        
        async with AsyncSessionLocal() as session:
            # Test loading data (should work even with empty database)
            await recommendation_engine.load_data(session)
            print("✓ Recommendation engine data loading works")
        
        return True
    except Exception as e:
        print(f"✗ Recommendation engine test failed: {e}")
        return False

async def test_authentication():
    """Test authentication functions."""
    try:
        from src.auth import get_password_hash, verify_password, create_access_token
        
        print("Testing authentication...")
        
        # Test password hashing
        password = "testpassword123"
        hashed = get_password_hash(password)
        if verify_password(password, hashed):
            print("✓ Password hashing and verification works")
        else:
            print("✗ Password verification failed")
            return False
        
        # Test token creation
        token = create_access_token({"sub": "testuser"})
        if token:
            print("✓ JWT token creation works")
        else:
            print("✗ JWT token creation failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Authentication test failed: {e}")
        return False

def test_imports():
    """Test that all modules can be imported."""
    try:
        print("Testing imports...")
        
        # Test config
        from src.config import settings
        print("✓ Config imported")
        
        # Test database
        from src.database import Base, get_db
        print("✓ Database imported")
        
        # Test models
        from src.models import User, Movie, Rating
        print("✓ Models imported")
        
        # Test schemas
        from src.schemas import UserCreate, MovieResponse, RatingCreate
        print("✓ Schemas imported")
        
        # Test routers
        from src.routers import auth_router, movies_router
        print("✓ Routers imported")
        
        # Test main app
        from src.main import app
        print("✓ Main app imported")
        
        return True
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False

async def run_tests():
    """Run all tests."""
    print("=" * 50)
    print("Movie Recommendation System - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database_connection),
        ("Authentication", test_authentication),
        ("TMDB Service", test_tmdb_service),
        ("Recommendation Engine", test_recommendation_engine),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} Test ---")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            if result:
                passed += 1
                print(f"✓ {test_name} test PASSED")
            else:
                print(f"✗ {test_name} test FAILED")
        except Exception as e:
            print(f"✗ {test_name} test ERROR: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to run.")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = asyncio.run(run_tests())
    sys.exit(0 if success else 1)
