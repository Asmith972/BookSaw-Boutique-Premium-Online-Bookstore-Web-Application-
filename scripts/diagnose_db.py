"""
Booksaw Boutique Script: diagnose_db.py
Auxiliary script or logic module.
"""

import os
from app import app, db, Book, Review

def diagnose():
    """
    Utility function to print out a summary of the current dataset.
    Checks for total books, sample reads, and potential duplicate reviews.
    """
    with app.app_context():
        books = Book.query.all()
        reviews = Review.query.all()
        
        print(f"Total Books: {len(books)}")
        print(f"Total Reviews: {len(reviews)}")
        
        print("\n--- Book Details (First 5) ---")
        for b in books[:5]:
            print(f"ID: {b.id} | Title: {b.title} | Price: {b.price} | Previous: {b.previous_price} | Cat: {b.category}")
            print(f"Description (Truncated): {b.description[:100]}...")
            print(f"Image: {b.image_path}")
            print("-" * 30)
            
        print("\n--- Review Details (First 10) ---")
        for r in reviews[:10]:
            print(f"Book ID: {r.book_id} | User: {r.user_name} | Rating: {r.rating} | Comment: {r.comment[:50]}...")
            print("-" * 30)

        # Check for duplicate names on the same book
        from sqlalchemy import func
        dupes = db.session.query(Review.book_id, Review.user_name, func.count('*')).group_by(Review.book_id, Review.user_name).having(func.count('*') > 1).all()
        if dupes:
            print("\n!!! DUPLICATE REVIEWS DETECTED !!!")
            for d in dupes:
                print(f"Book ID: {d[0]} | User: {d[1]} | Count: {d[2]}")
        else:
            print("\nNo duplicate reviews (same user on same book) detected in DB.")

if __name__ == "__main__":
    diagnose()
