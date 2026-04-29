import os
import time
from flask import Flask
from models import db, Book
from google import genai
from dotenv import load_dotenv

# Absolute paths are essential for persistence
BASE_DIR = r"c:\Users\asmit\Downloads\booksaw-2.0"
DB_PATH = os.path.join(BASE_DIR, "books.db")

load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

PROMPT_TEMPLATE = """You are an elite literary curator for a high-end luxury boutique 'London Boutique'. 
Write a sophisticated, detailed, and accurate description for the book: '{title}' by {author}.

The description should be 2-3 paragraphs (approx 200-300 words) and follow these rules:
1. Tone: Luxurious, intellectual, and inviting.
2. Content: Focus on core themes, cultural impact, and why it is a must-read masterpiece.
3. Accuracy: Ensure the description is factually correct regarding the book's plot or subject.
4. Professionalism: No hype or generic sales talk. Focus on quality.

Do not include any intro/outro text, just the description paragraphs.
"""

def enrich_all():
    with app.app_context():
        books = Book.query.all()
        total = len(books)
        print(f"Starting Robust Enrichment for {total} books targets: {DB_PATH}")
        
        for i, book in enumerate(books):
            # We enrich ALL books to ensure the "Large and Detailed" requirement is met everywhere
            print(f"[{i+1}/{total}] Processing: {book.title}...")
            
            try:
                response = client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=PROMPT_TEMPLATE.format(title=book.title, author=book.author)
                )
                
                new_desc = response.text.strip()
                if new_desc:
                    book.description = new_desc
                    db.session.commit()
                    print(f"   Successfully enriched and committed {book.title} ({len(new_desc)} chars)")
                else:
                    print(f"   Empty response for {book.title}")
                    
            except Exception as e:
                print(f"   Error processing {book.title}: {str(e)}")
                time.sleep(2)

if __name__ == "__main__":
    enrich_all()
