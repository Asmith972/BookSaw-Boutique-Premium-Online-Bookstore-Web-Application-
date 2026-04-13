"""
Booksaw Boutique Script: extract_from_supabase.py
Auxiliary script or logic module.
"""
import os
import json
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

def extract():
    url = os.getenv('DATABASE_URL')
    if not url:
        print("DATABASE_URL not found!")
        return
        
    if url.startswith('postgres://'):
        url = url.replace('postgres://', 'postgresql://', 1)
        
    engine = create_engine(url)
    
    with engine.connect() as conn:
        print("Connecting to Supabase...")
        
        # Get Books
        result = conn.execute(text("SELECT * FROM book"))
        books = [dict(row._mapping) for row in result.fetchall()]
        
        # Get Reviews
        result = conn.execute(text("SELECT * FROM review"))
        reviews = [dict(row._mapping) for row in result.fetchall()]
        
        data = {
            "books": books,
            "reviews": reviews
        }
        
        # Save for local seed
        with open('books_seed.json', 'w') as f:
            json.dump(books, f, indent=4)
            
        # Save raw dump
        with open('books_export.json', 'w') as f:
            json.dump(data, f, indent=4)
            
        print(f"Successfully extracted {len(books)} books and {len(reviews)} reviews.")

if __name__ == "__main__":
    extract()
