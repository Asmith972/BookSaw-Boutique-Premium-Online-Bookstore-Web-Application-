"""
Booksaw Boutique Script: refine_boutique_data.py
Auxiliary script or logic module.
"""

import os
import random
from datetime import datetime, timezone
from app import app, db, Book, Review, User
from werkzeug.security import generate_password_hash

def refine_data():
    with app.app_context():
        print("Boutique Data Overhaul: Starting...")
        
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
            print("Default Reviewer created.")

        # 2. Clear existing reviews and books for a clean slate
        try:
            Review.query.delete()
            Book.query.delete()
            db.session.commit()
            print("Database Purged. Initializing Elite Collection...")
        except Exception as e:
            print(f"Error purging: {e}")
            db.session.rollback()

        elite_books = [
            {
                "title": "The Master and Margarita",
                "author": "Mikhail Bulgakov",
                "price": 899.00,
                "previous_price": 1200.00,
                "image_path": "https://m.media-amazon.com/images/I/81k3yWvXbJL._AC_UF1000,1000_QL80_.jpg",
                "description": "A devastating satire of Soviet life and a wild, surrealist masterpiece where the Devil visits Moscow.",
                "category": "Classics"
            },
            {
                "title": "Dune",
                "author": "Frank Herbert",
                "price": 750.00,
                "previous_price": 999.00,
                "image_path": "https://m.media-amazon.com/images/I/81ym3QUd3KL._AC_UF1000,1000_QL80_.jpg",
                "description": "Set on the desert planet Arrakis, Dune is a story of political intrigue, mysticism, and the battle for the most precious substance in the universe.",
                "category": "Sci-Fi"
            },
            {
                "title": "Neuromancer",
                "author": "William Gibson",
                "price": 650.00,
                "previous_price": 850.00,
                "image_path": "https://m.media-amazon.com/images/I/91u41V7IuHL._AC_UF1000,1000_QL80_.jpg",
                "description": "The novel that defined the cyberpunk genre, following a washed-up computer hacker hired for one last job in cyberspace.",
                "category": "Technology"
            },
            {
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "price": 499.00,
                "previous_price": 699.00,
                "image_path": "https://m.media-amazon.com/images/I/81QuEGw8VPL._AC_UF1000,1000_QL80_.jpg",
                "description": "A timeless exploration of the American Dream, wealth, and unrequited love in the Jazz Age.",
                "category": "Classics"
            },
            {
                "title": "Meditations",
                "author": "Marcus Aurelius",
                "price": 399.00,
                "previous_price": 550.00,
                "image_path": "https://m.media-amazon.com/images/I/81-0v8Q7l8L._AC_UF1000,1000_QL80_.jpg",
                "description": "The private thoughts of the World's most powerful man on how to lead a virtuous, resilient life.",
                "category": "Self-Help"
            },
            {
                "title": "Foundation",
                "author": "Isaac Asimov",
                "price": 599.00,
                "previous_price": 800.00,
                "image_path": "https://m.media-amazon.com/images/I/81I6nU9kK0L._AC_UF1000,1000_QL80_.jpg",
                "description": "The story of a band of exiles who must navigate the collapse of a Galactic Empire using psychohistory.",
                "category": "Sci-Fi"
            },
            {
                "title": "The Alchemist",
                "author": "Paulo Coelho",
                "price": 299.00,
                "previous_price": 450.00,
                "image_path": "https://m.media-amazon.com/images/I/71aFt4+OTOL._AC_UF1000,1000_QL80_.jpg",
                "description": "A magical story about following your dreams and listening to your heart.",
                "category": "Adventure"
            },
            {
                "title": "Brave New World",
                "author": "Aldous Huxley",
                "price": 550.00,
                "previous_price": 750.00,
                "image_path": "https://m.media-amazon.com/images/I/91D4IQEQCxL._AC_UF1000,1000_QL80_.jpg",
                "description": "A chilling vision of a futuristic society where happiness is manufactured and individuality is suppressed.",
                "category": "Classics"
            },
            {
                "title": "The Picture of Dorian Gray",
                "author": "Oscar Wilde",
                "price": 450.00,
                "previous_price": 600.00,
                "image_path": "https://m.media-amazon.com/images/I/91fSjsc68XL._AC_UF1000,1000_QL80_.jpg",
                "description": "A philosophical novel reflecting on vanity, corruption, and the dual nature of man.",
                "category": "Romance"
            },
            {
                "title": "The Hobbit",
                "author": "J.R.R. Tolkien",
                "price": 699.00,
                "previous_price": 899.00,
                "image_path": "https://m.media-amazon.com/images/I/710+HcoP38L._AC_UF1000,1000_QL80_.jpg",
                "description": "The prelude to The Lord of the Rings, following Bilbo Baggins on an unexpected journey through Middle-earth.",
                "category": "Fantasy"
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

        reviewers = ["Julian V.", "Clara M.", "Arthur P.", "Elena S.", "Sebastian K.", "Mia L.", "Victor H.", "Isabella R."]

        for data in elite_books:
            book = Book(
                title=data['title'],
                author=data['author'],
                price=data['price'],
                previous_price=data['previous_price'],
                image_path=data['image_path'],
                description=data['description'],
                category=data['category']
            )
            db.session.add(book)
            db.session.flush()

            # Add 5-7 random unique reviews
            num_reviews = random.randint(5, 7)
            selected_temps = random.sample(review_templates, num_reviews)
            selected_users = random.sample(reviewers, num_reviews)
            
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
    refine_data()
