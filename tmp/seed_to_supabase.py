"""
Booksaw Boutique Script: seed_to_supabase.py
Auxiliary script or logic module.
"""
import os
import json
import psycopg2
from dotenv import load_dotenv

# Load Supabase Connection from .env
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def seed_supabase():
    # Load the reconstructed metadata
    with open('books_internet_seed.json', 'r') as f:
        books = json.load(f)

    try:
        # Connect to Supabase PostgreSQL
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # Create the books table if it doesn't exist
        # Ensuring a clean schema for the 86-book "Internet Collection"
        cur.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                category TEXT,
                description TEXT,
                price FLOAT,
                previous_price FLOAT,
                image_path TEXT,
                is_featured BOOLEAN DEFAULT FALSE,
                is_popular BOOLEAN DEFAULT TRUE,
                has_offer BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Clear existing books for a fresh production launch
        cur.execute("TRUNCATE TABLE books RESTART IDENTITY CASCADE")

        # Insert 86 books
        for book in books:
            cur.execute("""
                INSERT INTO books (title, author, category, description, price, previous_price, image_path, is_featured, is_popular, has_offer)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                book['title'],
                book['author'],
                book['category'],
                book['description'],
                book['price'],
                book['previous_price'],
                book['image_path'],
                book['is_featured'],
                book['is_popular'],
                book['has_offer']
            ))

        conn.commit()
        cur.close()
        conn.close()
        print(f"Successfully seeded {len(books)} books to Supabase!")

    except Exception as e:
        print(f"Error seeding Supabase: {e}")

if __name__ == "__main__":
    seed_supabase()
