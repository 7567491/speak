"""
Database Initialization Script
Creates all tables and inserts default competitors
"""
from database import init_db

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialization completed!")
