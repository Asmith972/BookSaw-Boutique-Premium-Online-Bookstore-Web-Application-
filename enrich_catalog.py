"""
Booksaw Boutique Script: enrich_catalog.py
Auxiliary script or logic module.
"""
import os
import json
import time
from dotenv import load_dotenv
import google.generativeai as genai
from app import app
from models import db, Book

# Load env for standalone run
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise Exception("GEMINI_API_KEY not found in environment.")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

def get_enriched_data(title, author, category):
    prompt = f"""
    You are a luxury literary curator for 'Booksaw Boutique'. 
    Generate realistic, sophisticated metadata for the book: '{title}' by {author} (Category: {category}).
    
    Return a JSON object with EXACTLY these keys:
    - description: A 2-paragraph sophisticated, poetic, and elite description (approx 100-150 words).
    - price: A realistic price in Indian Rupees (₹) for the current Indian market (Standard: 399-699, Premium: 799-1499, Collector: 1999-4999). Return as a float.
    - previous_price: A price 30-50% higher than 'price' to show a discount. Return as a float.
    - pages: Accurate page count for this specific book.
    - reading_time: Estimated reading time in hours.
    - format: One of 'Premium Hardcover', 'Archival Paperback', 'Collector Edition'.
    - language: 'English'.
    - edition: Realistic edition (e.g., 'Special Illustrated Edition', '20th Anniversary Edition', 'Standard First').

    Respond ONLY with the JSON object.
    """
    try:
        response = model.generate_content(prompt)
        # Clean up potential markdown formatting in response
        text = response.text.strip().replace('```json', '').replace('```', '')
        return json.loads(text)
    except Exception as e:
        print(f"Error enriching '{title}': {e}")
        return None

def enrich_catalog():
    """
    Iterates over the database and calls the Gemini AI to generate 
    luxury metadata (price, realistic pages, premium descriptions).
    This updates both the database and the source JSON seed file.
    """
    print("Initiating Elite Portfolio Enrichment Service (Unique Titles Mode)...")
    
    with app.app_context():
        all_books = Book.query.all()
        processed_titles = set()
        enriched_list = []
        failure_count = 0
        
        for i, book in enumerate(all_books):
            if book.title in processed_titles:
                continue
                
            print(f"[{i+1}/{len(all_books)}] Enriching: {book.title}...")
            
            data = get_enriched_data(book.title, book.author, book.category)
            
            if data:
                failure_count = 0 
                # Update all books with this title
                matching_books = Book.query.filter_by(title=book.title).all()
                for b in matching_books:
                    b.description = data.get('description', b.description)
                    b.price = data.get('price', b.price)
                    b.previous_price = data.get('previous_price', b.previous_price)
                    b.pages = data.get('pages', b.pages)
                    b.reading_time = data.get('reading_time', b.reading_time)
                    b.format = data.get('format', b.format)
                    b.language = data.get('language', b.language)
                    b.edition = data.get('edition', b.edition)
                
                processed_titles.add(book.title)
                print(f"   Done: ₹{book.price} | {book.pages} pages")
                
                enriched_list.append({
                    "title": book.title,
                    "author": book.author,
                    "category": book.category,
                    "description": book.description,
                    "price": book.price,
                    "previous_price": book.previous_price,
                    "image_path": book.image_path,
                    "is_featured": book.is_featured,
                    "is_popular": book.is_popular,
                    "has_offer": book.has_offer,
                    "pages": book.pages,
                    "format": book.format,
                    "reading_time": book.reading_time,
                    "language": book.language,
                    "edition": book.edition,
                    "rating": book.rating,
                    "review_count": book.review_count
                })
            else:
                failure_count += 1
                print(f"   Failed to enrich {book.title}.")
                if failure_count >= 3:
                    print("Critical: Multiple quota failures. Stopping enrichment to prevent lockout.")
                    break
            
            time.sleep(5) 

        db.session.commit()
        print("\nDatabase synchronization complete.")
        
        # Save to JSON for persistence
        seed_path = os.path.join(basedir, 'books_internet_seed.json')
        with open(seed_path, 'w') as f:
            json.dump(enriched_list, f, indent=4)
        print(f"Source manifest updated: {seed_path}")

if __name__ == "__main__":
    enrich_catalog()
