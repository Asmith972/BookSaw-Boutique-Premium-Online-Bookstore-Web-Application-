import os
import time
import sqlite3
from google import genai
from dotenv import load_dotenv

BASE_DIR = r"c:\Users\asmit\Downloads\booksaw-2.0"
DB_PATH = os.path.join(BASE_DIR, "books.db")
load_dotenv(os.path.join(BASE_DIR, ".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

PROMPT_TEMPLATE = """You are an elite literary curator for a luxury boutique 'London Boutique'. 
Write a sophisticated, detailed, and accurate description for the book: '{title}' by {author}.

The description should be 2-3 paragraphs (approx 200-300 words).
Tone: Luxurious, intellectual.
Accuracy: Ensure it reflects the actual plot or subject.

Just the paragraphs, no intro."""

def cleanup():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Target only those still short (< 300 chars)
    cursor.execute("SELECT id, title, author FROM book WHERE length(description) < 300 OR description IS NULL")
    remaining = cursor.fetchall()
    
    print(f"Remaining short descriptions: {len(remaining)}")
    
    for bib_id, title, author in remaining:
        print(f"Processing: {title}...")
        try:
            response = client.models.generate_content(
                model='gemini-2.0-flash',
                contents=PROMPT_TEMPLATE.format(title=title, author=author)
            )
            new_desc = response.text.strip()
            if new_desc:
                cursor.execute("UPDATE book SET description = ? WHERE id = ?", (new_desc, bib_id))
                conn.commit()
                print(f"   Updated {title}")
            time.sleep(1) # Breathe
        except Exception as e:
            print(f"   Error: {e}")
            time.sleep(3)
            
    conn.close()

if __name__ == "__main__":
    cleanup()
