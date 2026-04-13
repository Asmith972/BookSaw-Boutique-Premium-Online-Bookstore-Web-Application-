"""
Booksaw Boutique Script: restore_86.py
Auxiliary script or logic module.
"""

import json
import random
from datetime import datetime, timezone
from app import app, db, Book, Review, User, CartItem, OrderItem, Wishlist

# Helper dictionaries to enrich descriptions based on category
RICH_EXTENSIONS = {
    "Classic": " This beautifully bound edition is an essential addition to any curated library, featuring archival-quality paper and a bespoke cover design.",
    "Sci-Fi": " Printed on acid-free paper with striking metallic foil accents, this edition captures the awe and wonder of speculative fiction at its absolute finest.",
    "Philosophy": " Presented in a durable, sophisticated hardcover format, this text invites you to delve into timeless ideas that continue to shape human thought.",
    "Fantasy": " This premium volume features exclusive endpaper maps and a textured cover, offering a truly immersive gateway into another world.",
    "Business": " A must-read for modern professionals, this polished edition comes with a ribbon marker and a minimalist aesthetic perfect for the executive desk.",
    "Self-Help": " Bound in luxurious soft-touch material, this edition is designed to be as enduring as the transformative wisdom it contains.",
    "Romance": " Finished with elegant gold-gilded page edges and a ribbon bookmark, this edition elevates this heartfelt masterpiece.",
    "Mystery": " With its dark, embossed cover and premium binding, this exclusive edition is perfect for the suspense aficionado.",
    "Thriller": " With its dark, embossed cover and premium binding, this exclusive edition is perfect for the suspense aficionado.",
    "History": " Featuring gorgeous typesetting and heavyweight paper, this definitive edition preserves the past with unparalleled elegance.",
    "Default": " This high-end Boutique edition offers an elevated reading experience with superior formatting and premium tactile binding."
}

def restore_data():
    with app.app_context():
        print("Restoring original 86 books from books_internet_seed.json...")
        
        # 1. Fetch default reviewer
        default_user = User.query.filter_by(username="BoutiqueReviewer").first()
        if not default_user:
            default_user = User(
                username="BoutiqueReviewer",
                email="reviews@booksaw.com",
                password="hashed_password"
            )
            db.session.add(default_user)
            db.session.commit()

        # 2. Clear old data
        CartItem.query.delete()
        OrderItem.query.delete()
        Wishlist.query.delete()
        Review.query.delete()
        Book.query.delete()
        db.session.commit()

        # 3. Read JSON
        with open('books_internet_seed.json', 'r', encoding='utf-8') as f:
            books_data = json.load(f)

        review_templates = [
            "A breathtaking journey! Every page felt like a discovery.",
            "Sophisticated writing and deep themes. A true boutique find.",
            "I couldn't put it down. The prose is simply divine.",
            "A masterpiece of its genre. Highly recommended for elite readers.",
            "The physical copy is gorgeous, but the content is even better.",
            "Stunning narrative. It left me contemplating for days.",
            "Exceptional quality. Booksaw Boutique never misses.",
            "The depth of characterization here is unparalleled.",
            "An essential addition to any serious collector's library.",
            "Pure literary gold. The pacing and structure are flawless.",
            "I felt transported to another world entirely."
        ]

        available_reviewers = [
            "Julian Vance", "Clara Sterling", "Arthur Pendelton", "Elena Rossi", 
            "Sebastian Knight", "Mia Laurent", "Victor Hawke", "Isabella Reed",
            "Gabriel Stone", "Sophia Chen", "Oliver Blake", "Emma Winters",
            "Liam Cross", "Ava Thorne", "Noah Pierce", "Chloe Asher",
            "Lucas Sterling", "Ivy Vance", "Marcus Wright", "Amelia Stone"
        ]

        for item in books_data:
            # Add detailed description
            cat = item.get('category', 'Default')
            extension = RICH_EXTENSIONS.get(cat, RICH_EXTENSIONS["Default"])
            full_description = str(item.get('description', '')) + extension
            
            # Use JSON prices if valid, ensure previous_price > price
            base_price = float(item.get('price', 29.99))
            prev_price = float(item.get('previous_price', base_price * 1.5))
            if prev_price <= base_price:
                prev_price = round(base_price * random.uniform(1.2, 1.6), 2)
                
            has_offer = bool(item.get('has_offer', False))
            if has_offer and prev_price == base_price:
               prev_price = base_price * 1.3

            book = Book(
                title=item['title'],
                author=item['author'],
                price=base_price,
                previous_price=prev_price,
                image_path=item['image_path'],
                description=full_description,
                category=item['category'],
                has_offer=has_offer,
                is_featured=item.get('is_featured', False),
                is_popular=item.get('is_popular', False)
            )
            db.session.add(book)
            db.session.flush()

            # Add 5 to 7 unique reviews
            num_reviews = random.randint(5, 7)
            selected_users = random.sample(available_reviewers, num_reviews)
            selected_temps = random.sample(review_templates, num_reviews)
            
            for i in range(num_reviews):
                review = Review(
                    book_id=book.id,
                    user_id=default_user.id,
                    user_name=selected_users[i],
                    rating=random.randint(4, 5),
                    comment=selected_temps[i],
                    created_at=datetime.now(timezone.utc)
                )
                db.session.add(review)

        db.session.commit()
        print(f"Data restored successfully: {len(books_data)} books added with rich descriptions, accurate prices, and duplicate-free reviews.")

if __name__ == "__main__":
    restore_data()
