"""
Booksaw Boutique Script: refine_final.py
Auxiliary script or logic module.
"""

import os
import random
from app import app, db, Book, Review, User, CartItem, OrderItem, Wishlist
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone

def refine_final():
    with app.app_context():
        print("Boutique Data Final Fix: Starting...")
        
        # 1. Ensure a default reviewer user exists
        default_user = User.query.filter_by(username="BoutiqueReviewer").first()
        if not default_user:
            default_user = User(
                username="BoutiqueReviewer",
                email="reviews@booksaw.com",
                password=generate_password_hash("boutique123")
            )
            db.session.add(default_user)
            db.session.commit()

        # 2. Clear all dependencies first to avoid Foreign Key errors
        CartItem.query.delete()
        OrderItem.query.delete()
        Wishlist.query.delete()
        Review.query.delete()
        Book.query.delete()
        db.session.commit()
        print("Database Purged of old books.")

        elite_books = [
            {
                "title": "Dune (Elite Edition)",
                "author": "Frank Herbert",
                "price": 299.00,
                "previous_price": 599.00,
                "image_path": "images/internet_cover_dune.jpg",
                "description": "Set on the desert planet Arrakis, Dune is a story of political intrigue, mysticism, and the battle for the most precious substance in the universe. This edition features an exclusive foreword, annotations, and premium ribbed paper. A true collector's piece.",
                "category": "Sci-Fi",
                "has_offer": True
            },
            {
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "price": 149.00,
                "previous_price": 499.00,
                "image_path": "images/internet_cover_the_great_gatsby.jpg",
                "description": "A timeless exploration of the American Dream, wealth, and unrequited love in the Jazz Age. The dazzling aesthetic of the 1920s is perfectly captured in this deluxe, embossed hardcover edition with gold foil accents.",
                "category": "Classics",
                "has_offer": True
            },
            {
                "title": "Atomic Habits",
                "author": "James Clear",
                "price": 449.00,
                "previous_price": 600.00,
                "image_path": "images/internet_cover_atomic_habits.jpg",
                "description": "No matter your goals, Atomic Habits offers a proven framework for improving every day. James Clear, one of the world's leading experts on habit formation, reveals practical strategies. Premium edition includes a workbook.",
                "category": "Self-Help",
                "has_offer": True
            },
            {
                "title": "Sapiens: A Brief History",
                "author": "Yuval Noah Harari",
                "price": 550.00,
                "previous_price": 750.00,
                "image_path": "images/internet_cover_sapiens.jpg",
                "description": "From a renowned historian comes a groundbreaking narrative of humanity’s creation and evolution—a #1 international bestseller. This edition features full-color illustrations and maps printed on archival quality paper.",
                "category": "Business",
                "has_offer": False
            },
            {
                "title": "The Martian",
                "author": "Andy Weir",
                "price": 380.00,
                "previous_price": 490.00,
                "image_path": "images/internet_cover_the_martian.jpg",
                "description": "Six days ago, astronaut Mark Watney became one of the first people to walk on Mars. Now, he's sure he'll be the first person to die there. A gripping tale of survival, engineering, and human spirit.",
                "category": "Sci-Fi",
                "has_offer": True
            },
            {
                "title": "To Kill a Mockingbird",
                "author": "Harper Lee",
                "price": 400.00,
                "previous_price": 500.00,
                "image_path": "images/internet_cover_to_kill_a_mockingbird.jpg",
                "description": "The unforgettable novel of a childhood in a sleepy Southern town and the crisis of conscience that rocked it. This 50th-anniversary luxury edition features a leather-bound cover and gold-gilded edges.",
                "category": "Classics",
                "has_offer": False
            },
            {
                "title": "Harry Potter and the Sorcerer's Stone",
                "author": "J.K. Rowling",
                "price": 650.00,
                "previous_price": 899.00,
                "image_path": "images/internet_cover_harry_potter_and_the_sorcerers_stone.jpg",
                "description": "The book that started a global phenomenon. Join Harry on his first year at Hogwarts School of Witchcraft and Wizardry. Features original cover art in a spectacular boutique matte finish.",
                "category": "Fantasy",
                "has_offer": True
            },
            {
                "title": "The Da Vinci Code",
                "author": "Dan Brown",
                "price": 320.00,
                "previous_price": 450.00,
                "image_path": "images/internet_cover_the_da_vinci_code.jpg",
                "description": "A heart-racing thriller full of codes, puzzles, and history. Follow Harvard symbologist Robert Langdon as he uncovers a millennium-old secret. This special illustrated edition brings the art and locations to life.",
                "category": "Adventure",
                "has_offer": True
            },
            {
                "title": "1984 (Premium Artifact Edition)",
                "author": "George Orwell",
                "price": 499.00,
                "previous_price": 650.00,
                "image_path": "images/internet_cover_1984.jpg",
                "description": "Among the seminal texts of the 20th century, Nineteen Eighty-Four is a rare work that grows more haunting as its futuristic purgatory becomes more real. Housed in a distressed, dystopian slipcase.",
                "category": "Classics",
                "has_offer": False
            },
            {
                "title": "The Hobbit",
                "author": "J.R.R. Tolkien",
                "price": 599.00,
                "previous_price": 850.00,
                "image_path": "images/internet_cover_the_hobbit.jpg",
                "description": "A great modern classic and the prelude to The Lord of the Rings. Bilbo Baggins is a hobbit who enjoys a comfortable, unambitious life, rarely traveling any farther than his pantry or cellar. Includes Tolkien's own illustrations.",
                "category": "Fantasy",
                "has_offer": True
            }
        ]

        review_templates = [
            "A breathtaking journey! Every page felt like a discovery.",
            "Sophisticated writing and deep themes. A true boutique find.",
            "I couldn't put it down. The prose is simply divine.",
            "A masterpiece of its genre. Highly recommended for elite readers.",
            "The physical copy is gorgeous, but the content is even better.",
            "Stunning narrative. It left me contemplating for days.",
            "Wait, I've read this three times and still find new depth.",
            "Exceptional quality. Booksaw Boutique never misses.",
            "The depth of characterization here is unparalleled.",
            "An essential addition to any serious collector's library.",
            "Pure literary gold. The pacing and structure are flawless.",
            "I felt transported to another world entirely."
        ]

        # Use 10 absolutely unique reviewer names
        available_reviewers = [
            "Julian Vance", "Clara Sterling", "Arthur Pendelton", "Elena Rossi", 
            "Sebastian Knight", "Mia Laurent", "Victor Hawke", "Isabella Reed",
            "Gabriel Stone", "Sophia Chen", "Oliver Blake", "Emma Winters",
            "Liam Cross", "Ava Thorne", "Noah Pierce", "Chloe Asher"
        ]

        for data in elite_books:
            book = Book(
                title=data['title'],
                author=data['author'],
                price=data['price'],
                previous_price=data['previous_price'],
                image_path=data['image_path'],
                description=data['description'],
                category=data['category'],
                has_offer=data['has_offer'],
                is_featured=random.choice([True, False]),
                is_popular=random.choice([True, False])
            )
            db.session.add(book)
            db.session.flush()

            # Generate exactly 5 to 7 reviews per book
            num_reviews = random.randint(5, 7)
            # Pick UNIQUE users for this specific book to avoid duplicates on the same book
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
        print(f"Boutique Data Overhaul: SUCCESS. {len(elite_books)} books and reviews seeded.")

if __name__ == "__main__":
    refine_final()
