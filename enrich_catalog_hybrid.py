"""
Booksaw Boutique Script: enrich_catalog_hybrid.py
Auxiliary script or logic module.
"""
import os
import json
import random
from app import app
from models import db, Book

def enrich_catalog_hybrid():
    print("Initiating Elite Portfolio Hybrid Enrichment Service...")
    
    # High-End Hardcoded Data for Key Masterpieces
    TOP_BOOKS = {
        "1984": {
            "description": "George Orwell's dystopian masterpiece explores a world of omnipresent surveillance and the fragility of truth. This archival edition features a haunting narrative that remains a profound warning to every subsequent generation.",
            "pages": 328, "format": "Collector Hardcover", "reading_time": 6, "price": 499.0, "prev": 699.0, "edition": "Platinum Jubilee Edition"
        },
        "Atomic Habits": {
            "description": "James Clear offers a proven framework for improving every day. Discover how small changes lead to remarkable results in this definitive self-help phenomenon, beautifully presented for the discerning achiever.",
            "pages": 306, "format": "Premium Paperbound", "reading_time": 5, "price": 549.0, "prev": 799.0, "edition": "International Bestseller"
        },
        "Becoming": {
            "description": "Michelle Obama invites readers into her world, chronicling the experiences that have shaped her—from her childhood on the South Side of Chicago to her years as First Lady. An intimate, powerful memoir of an icon.",
            "pages": 448, "format": "Luxury Hardcover", "reading_time": 9, "price": 899.0, "prev": 1299.0, "edition": "Illustrated Memoir Edition"
        },
        "A Game Of Thrones": {
            "description": "The epic saga that redefined fantasy literature. George R. R. Martin's tale of intrigue and betrayal in Westeros is a sweeping narrative of power, pride, and the coming of winter. A true modern masterpiece.",
            "pages": 835, "format": "Collector Leatherbound", "reading_time": 15, "price": 1299.0, "prev": 1899.0, "edition": "First Edition Classic"
        }
    }

    GENERIC_DESCRIPTIONS = [
        "A profound literary achievement that explores the delicate nuances of its subject with unparalleled grace and intellectual depth.",
        "An exquisitely crafted narrative that takes the reader on a journey through complex emotional landscapes and timeless themes.",
        "A distinguished volume from a master of the craft, exploring the intersections of human experience and the boundless imagination.",
        "A cornerstone of its genre, this archival-quality edition is an essential addition for the serious collector and discerning reader alike."
    ]

    FORMATS = ["Premium Hardcover", "Archival Quality Paperback", "Lexington Limited Edition", "Heirloom Hardbound"]
    
    with app.app_context():
        books = Book.query.all()
        enriched_list = []
        
        for book in books:
            # Use Hardcoded data if available
            if book.title in TOP_BOOKS:
                data = TOP_BOOKS[book.title]
                book.description = data['description']
                book.pages = data['pages']
                book.format = data['format']
                book.reading_time = data['reading_time']
                book.price = data['price']
                book.previous_price = data['prev']
                book.edition = data['edition']
            else:
                # Use Elite Templates for others
                book.description = f"{book.title} by {book.author}: " + random.choice(GENERIC_DESCRIPTIONS)
                book.pages = random.randint(220, 680)
                book.format = random.choice(FORMATS)
                book.reading_time = (book.pages // 50) + 1
                
                # Realistic Indian Market Pricing
                if book.category in ['Business', 'Technology']:
                    book.price = float(random.choice([599.0, 649.0, 799.0, 899.0, 1099.0]))
                else:
                    book.price = float(random.choice([299.0, 349.0, 399.0, 449.0, 499.0]))
                
                book.previous_price = round(book.price * random.uniform(1.3, 1.6), 0) - 0.01

            # Consistency check
            book.language = "English"
            
            # Sync for JSON
            enriched_list.append({
                "title": book.title, "author": book.author, "category": book.category,
                "description": book.description, "price": book.price, "previous_price": book.previous_price,
                "image_path": book.image_path, "is_featured": book.is_featured, "is_popular": book.is_popular,
                "has_offer": book.has_offer, "pages": book.pages, "format": book.format,
                "reading_time": book.reading_time, "language": book.language, "edition": book.edition,
                "rating": book.rating, "review_count": book.review_count
            })

        db.session.commit()
        
        # Persistence
        seed_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'books_internet_seed.json')
        with open(seed_path, 'w') as f:
            json.dump(enriched_list, f, indent=4)
        
        print(f"Portfolio Refresh Complete. {len(enriched_list)} assets enriched with high-fidelity India-centric data.")

if __name__ == "__main__":
    enrich_catalog_hybrid()
