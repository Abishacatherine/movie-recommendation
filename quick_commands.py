#!/usr/bin/env python3
"""
Quick database commands - INSERT, DELETE, UPDATE
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

async def run_commands():
    """Run quick database commands."""
    try:
        from src.database import AsyncSessionLocal
        from sqlalchemy import text
        
        async with AsyncSessionLocal() as db:
            print("🗄️ Quick Database Commands")
            print("=" * 40)
            
            # EXAMPLE COMMANDS - MODIFY THESE:
            
            # 1. INSERT a new rating
            print("📝 Adding new rating...")
            await db.execute(text("""
                INSERT INTO ratings (user_id, movie_id, rating, created_at, updated_at) 
                VALUES (1, 10, 4.5, datetime('now'), datetime('now'))
            """))
            
            # 2. UPDATE an existing rating
            print("✏️ Updating rating...")
            await db.execute(text("""
                UPDATE ratings 
                SET rating = 5.0, updated_at = datetime('now')
                WHERE user_id = 1 AND movie_id = 2
            """))
            
            # 3. DELETE a rating
            print("🗑️ Deleting rating...")
            await db.execute(text("""
                DELETE FROM ratings 
                WHERE user_id = 1 AND movie_id = 26
            """))
            
            # 4. INSERT a new user
            print("👤 Adding new user...")
            await db.execute(text("""
                INSERT INTO users (username, email, hashed_password, is_active, created_at, updated_at) 
                VALUES ('testuser', 'test@example.com', 'hashed_password_here', 1, datetime('now'), datetime('now'))
            """))
            
            # COMMIT all changes
            await db.commit()
            
            # 5. CHECK results
            print("\n📊 Current ratings:")
            result = await db.execute(text("""
                SELECT u.username, m.title, r.rating 
                FROM ratings r 
                JOIN users u ON r.user_id = u.id 
                JOIN movies m ON r.movie_id = m.id 
                ORDER BY r.rating DESC
            """))
            
            for username, title, rating in result:
                print(f"  • {username}: {title} = {rating} stars")
            
            print("\n✅ Commands executed successfully!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        await db.rollback()

if __name__ == "__main__":
    asyncio.run(run_commands())
