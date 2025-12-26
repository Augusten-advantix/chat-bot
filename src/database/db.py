import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

def create_connection():
    """Create a database connection to the MySQL database specified in .env"""
    connection = None
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            passwd=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "ai_chat_app")
        )
        # Assuming DB exists, if not we might need to create it. 
        # For simplicity, let's assume the DB 'ai_chat_app' is created 
        # or we connect to root to create it.
        
    except Error as e:
        print(f"The error '{e}' occurred")
        
        # Fallback: Try connecting without DB name to create it
        if "Unknown database" in str(e):
            try:
                connection = mysql.connector.connect(
                    host=os.getenv("DB_HOST", "localhost"),
                    user=os.getenv("DB_USER", "root"),
                    passwd=os.getenv("DB_PASSWORD", "")
                )
                cursor = connection.cursor()
                db_name = os.getenv("DB_NAME", "ai_chat_app")
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
                print(f"Database {db_name} created successfully")
                connection.database = db_name
            except Error as e2:
                print(f"Failed to create database: {e2}")
                return None

    return connection

def init_db():
    """Initialize the database tables"""
    connection = create_connection()
    if connection is not None:
        try:
            cursor = connection.cursor()
            
            # Users Table
            create_users_table = """
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
            """
            
            # Chats Table
            create_chats_table = """
            CREATE TABLE IF NOT EXISTS chats (
                chat_id VARCHAR(36) PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(100),
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            ) ENGINE=InnoDB
            """
            
            # Messages Table
            create_messages_table = """
            CREATE TABLE IF NOT EXISTS messages (
                message_id INT AUTO_INCREMENT PRIMARY KEY,
                chat_id VARCHAR(36) NOT NULL,
                sender ENUM('user', 'ai') NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(chat_id)
            ) ENGINE=InnoDB
            """
            
            cursor.execute(create_users_table)
            cursor.execute(create_chats_table)
            cursor.execute(create_messages_table)
            connection.commit()
            print("Tables initialized successfully")
            
        except Error as e:
            print(f"The error '{e}' occurred during initialization")
        finally:
            connection.close()

if __name__ == '__main__':
    init_db()
