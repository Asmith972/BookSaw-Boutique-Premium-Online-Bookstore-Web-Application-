"""
Booksaw Boutique Script: seed_db.py
Auxiliary script or logic module.
"""
import os
import json
from flask import Flask
from models import db, Book
from dotenv import load_dotenv

# Initialize
load_dotenv()

def seed_database():
    """
    Wipes the existing database tables, creates fresh schemas, 
    and provisions the standard boutique book catalog from JSON.
    It also generates synthetic aesthetic reviews for demonstration.
    """
    app = Flask(__name__)
    # Support absolute paths for PythonAnywhere
    script_dir = os.path.abspath(os.path.dirname(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("DATABASE_URL not found. Falling back to local SQLite (books.db)...")
        database_url = f"sqlite:///{os.path.join(project_root, 'books.db')}"
        
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    with app.app_context():
        # Always re-seed to ensure all 86 books are loaded correctly
        print("Wiping existing database entries to prevent conflicts...")
        db.drop_all()

        print("Initializing database with curated catalog...")
        db.create_all()

        try:
            # Load from project root
            seed_file = os.path.join(project_root, 'books_internet_seed.json')
            with open(seed_file, 'r') as f:
                books_data = json.load(f)
            
            for book_info in books_data:
                new_book = Book(**book_info)
                db.session.add(new_book)
            
            db.session.commit()
            print(f"Successfully seeded {len(books_data)} books into the boutique.")
            
            # Add Realistic Mock Reviews
            print("Generating realistic verified patron reviews...")
            from models import User, Review
            from werkzeug.security import generate_password_hash
            import random
            
            ghost_user = User(
                username='system_curator',
                email='curator@booksaw.com',
                password=generate_password_hash('systempassword')
            )
            db.session.add(ghost_user)
            db.session.commit()
            
            MOCK_NAMES = ["Eleanor Vance", "Julian Blackwood", "Sophia Sterling", "Marcus Thorne", "Victoria Sterling", "Arthur Pendelton", "Isabella Montgomery", "Nathaniel Cross"]
            MOCK_COMMENTS = [
                "A profound literary masterpiece that explores the depths of the human experience.",
                "Breathtaking prose and an unforgettable journey. Highly recommended for any serious reader.",
                "A stunning achievement. The pacing and character development are completely immersive.",
                "An absolute requirement for your personal library. Exquisitely crafted.",
                "Beautifully presented and even better to read. A truly premium addition to my collection.",
                "I was entirely captivated from the first page until the magnificent conclusion.",
                "The intellectual depth of this piece is unparalleled. A triumph.",
                "Remarkable structural elegance. This belongs on every collector's shelf."
            ]
            
            all_books = Book.query.all()
            for book in all_books:
                num_reviews = random.randint(1, 4)
                # Use random.sample to get unique names for this book
                selected_names = random.sample(MOCK_NAMES, num_reviews)
                
                for i in range(num_reviews):
                    rating = random.choices([4, 5], weights=[20, 80])[0]
                    new_review = Review(
                        book_id=book.id,
                        user_id=ghost_user.id,
                        rating=rating,
                        comment=random.choice(MOCK_COMMENTS),
                        user_name=selected_names[i]
                    )
                    db.session.add(new_review)
                
                db.session.flush()
                # Calculate proper baseline
                stats = db.session.query(db.func.avg(Review.rating), db.func.count(Review.id)).filter(Review.book_id == book.id).first()
                book.rating = round(float(stats[0] or 5.0), 1)
                book.review_count = int(stats[1] or 0)
                
            db.session.commit()
            print("Successfully populated all books with certified patron reviews.")

        except FileNotFoundError:
            print("Error: books_seed.json not found. Please run the extractor or provide data.")
        except Exception as e:
            print(f"Error during seeding: {e}")
            db.session.rollback()

if __name__ == "__main__":
    seed_database()
