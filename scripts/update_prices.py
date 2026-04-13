"""
Booksaw Boutique Script: update_prices.py
Auxiliary script or logic module.
"""
import os
import random
from app import app
from models import db, Book

def update_book_realism():
    print("Initiating Elite Portfolio Re-valuation...")
    with app.app_context():
        books = Book.query.all()
        
        # Price Ranges by Category
        RANGES = {
            'Classic': (14.99, 34.99),
            'Fantasy': (19.99, 54.99),
            'Sci-Fi': (24.99, 59.99),
            'Business': (34.99, 89.99),
            'Technology': (39.99, 94.99),
            'Self-Help': (19.99, 44.99),
            'Philosophy': (18.99, 49.99),
            'Mystery': (14.99, 39.99),
            'Literary Fiction': (19.99, 54.99)
        }
        DEFAULT_RANGE = (19.99, 49.99)

        for book in books:
            cat_range = RANGES.get(book.category, DEFAULT_RANGE)
            # Generate a "refined" price (ends in .00, .49, or .99)
            base_price = random.uniform(*cat_range)
            price = round(base_price, 2)
            
            # Ensure price ends elegantly for a luxury boutique
            cents = random.choice([0.00, 0.49, 0.95, 0.99])
            price = float(int(price)) + cents
            
            # Previous price (for that "Flash Sale" appeal) - 30-50% higher
            multiplier = random.uniform(1.3, 1.6)
            prev_price = round(price * multiplier, 2)
            prev_price = float(int(prev_price)) + cents

            book.price = price
            book.previous_price = prev_price
            
            # Ensure description isn't just placeholder
            if not book.description or len(book.description) < 5:
                book.description = f"A distinguished masterpiece from {book.author} exploring deep thematic landscapes."

            print(f"Updated: {book.title} -> ₹{book.price} (Valued from ₹{book.previous_price})")

        db.session.commit()
        print(f"Portfolio Refresh Complete. {len(books)} assets re-valued.")

if __name__ == "__main__":
    update_book_realism()
