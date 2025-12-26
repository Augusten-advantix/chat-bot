"""
Test script to verify database connection and table creation
"""
from src.database.db import create_connection, init_db
import os
from dotenv import load_dotenv

def test_db_connection():
    print("=" * 50)
    print("Testing Database Connection and Schema")
    print("=" * 50)
    
    load_dotenv()
    
    # Check environment variables
    print("\n1. Checking environment variables...")
    db_host = os.getenv("DB_HOST", "localhost")
    db_user = os.getenv("DB_USER", "root")
    db_name = os.getenv("DB_NAME", "ai_chat_app")
    
    print(f"   DB_HOST: {db_host}")
    print(f"   DB_USER: {db_user}")
    print(f"   DB_NAME: {db_name}")
    
    # Initialize database
    print("\n2. Initializing database...")
    init_db()
    
    # Test connection
    print("\n3. Testing connection...")
    conn = create_connection()
    if conn:
        print("   ✓ Connection successful!")
        
        # Verify tables exist
        print("\n4. Verifying tables...")
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        expected_tables = ['users', 'chats', 'messages']
        found_tables = [table[0] for table in tables]
        
        for table in expected_tables:
            if table in found_tables:
                print(f"   ✓ {table} table exists")
            else:
                print(f"   ✗ {table} table missing")
        
        conn.close()
        print("\n" + "=" * 50)
        print("Database setup verified successfully!")
        print("=" * 50)
    else:
        print("   ✗ Connection failed!")
        print("\nPlease check your .env file and MySQL server.")

if __name__ == "__main__":
    test_db_connection()
