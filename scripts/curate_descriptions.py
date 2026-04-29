import os
import time
from app import app, db, Book
from google import genai
from dotenv import load_dotenv

load_dotenv()

# --- Database Path Correction ---
basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
db_path = os.path.join(basedir, 'books.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

PROMPT_TEMPLATE = """You are an elite literary curator for a high-end luxury boutique 'London Boutique'. 
Write a sophisticated, detailed, and accurate description for the book: '{title}' by {author}.

The description should be 2-3 paragraphs (approx 150-250 words) and follow these rules:
1. Tone: Luxurious, intellectual, and inviting.
2. Content: Focus on core themes, cultural impact, and why it is a must-read masterpiece.
3. Accuracy: Ensure the description is factually correct regarding the book's plot or subject.
4. Professionalism: No hype or generic sales talk. Focus on quality.

Do not include any intro/outro text, just the description paragraphs.
"""

def enrich_descriptions():
    with app.app_context():
        books = Book.query.all()
        total = len(books)
        
        print(f"Starting Elite Enrichment for {total} books...")
        
        for i, book in enumerate(books):
            # Skip if already long enough (optional, but requested to make sure ALL are detailed)
            # if len(book.description or "") > 500:
            #     continue
                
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
                    print(f"   Successfully enriched {book.title}")
                else:
                    print(f"   Empty response for {book.title}")
                    
            except Exception as e:
                print(f"   Error processing {book.title}: {str(e)}")
                # Potentially wait a bit for rate limits
                time.sleep(2)
                
        print("Enrichment Complete.")

if __name__ == "__main__":
    enrich_descriptions()
