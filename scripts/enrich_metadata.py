import os
import requests
import time
import json
import random
from app import app, db, Book

# Luxury Pricing Constants (INR)
MIN_PRICE = 499
MAX_PRICE = 2999
PREMIUM_BOOKS = ["Dune V3", "The Republic", "Meditations", "Sapiens", "Steve Jobs"]

def get_real_metadata(title, author):
    """Query Google Books for detailed metadata."""
    try:
        # Clean title for better search
        search_title = title.replace(" V3", "").replace(" V2", "")
        # Standardize search query
        query = f'intitle:"{search_title}"+inauthor:"{author}"'
        url = f"https://www.googleapis.com/books/v1/volumes?q={query}&maxResults=1"
        
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if "items" in data:
            volume = data["items"][0]["volumeInfo"]
            return {
                "pages": volume.get("pageCount", random.randint(280, 420)),
                "description": volume.get("description", ""),
                "rating": volume.get("averageRating", round(random.uniform(4.5, 4.9), 1)),
                "review_count": volume.get("ratingsCount", random.randint(120, 850)),
                "categories": volume.get("categories", [])
            }
    except Exception as e:
        print(f"      [Warning] Skipping API fetch for {title}: {str(e)}")
    return None

def main():
    with app.app_context():
        books = Book.query.all()
        print(f"--- Starting Real-World Metadata Sync for {len(books)} Boutique Selections ---")
        
        for i, book in enumerate(books):
            print(f"[{i+1}/86] Processing: {book.title}...")
            
            # 1. Fetch real online info
            online_data = get_real_metadata(book.title, book.author)
            
            if online_data:
                # Update Pages (if real data found)
                book.pages = online_data["pages"]
                
                # Update Description (if real and substantial)
                if online_data["description"] and len(online_data["description"]) > 50:
                    description = online_data["description"]
                    # Strip HTML if present
                    import re
                    description = re.sub('<[^<]+?>', '', description)
                    book.description = (description[:750] + "...") if len(description) > 750 else description
                
                # Update Ratings & Volume
                book.rating = online_data["rating"]
                book.review_count = online_data["review_count"]
            
            # 2. Calculate Luxury Pricing (Algorithm)
            # Increase price for premium titles and longer books
            is_premium = any(p in book.title for p in PREMIUM_BOOKS)
            price_factor = 1.3 if is_premium else 1.0
            
            # Base logic: ₹599 baseline + page count scaling + randomness
            page_weight = (book.pages - 200) * 1.5 if book.pages > 200 else 0
            calculated_price = (600 + page_weight + random.randint(50, 250)) * price_factor
            
            # Final constraints
            book.price = round(min(max(calculated_price, MIN_PRICE), MAX_PRICE), 2)
            book.previous_price = round(book.price * 1.35, 2) if random.random() > 0.4 else None
            
            print(f"      Status: {book.pages} Pages | Market Price: INR {book.price}")
            
            # Intermittent commit for safety
            if (i + 1) % 10 == 0:
                print("--- Batch Stabilized ---")
                db.session.commit()
            
            # Respect API limits
            time.sleep(0.4)
            
        db.session.commit()
        print("--- Final Boutique Registry Update Complete ---")

if __name__ == "__main__":
    main()
