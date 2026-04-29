import os
import time
import sqlite3
from google import genai
from dotenv import load_dotenv

# Absolute path to ensure we hit the right file
DB_PATH = r"c:\Users\asmit\Downloads\booksaw-2.0\books.db"
ENV_PATH = r"c:\Users\asmit\Downloads\booksaw-2.0\.env"

load_dotenv(ENV_PATH)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

PROMPT_TEMPLATE = """You are an elite literary curator for 'London Boutique'. 
Write a sophisticated, detailed masterpiece description for: '{title}' by {author}.

Requirements:
1. Length: 3 detailed paragraphs (approx 250-350 words).
2. Content: Analyze the deeper themes, the author's intent, and the book's lasting legacy.
3. Tone: High-end boutique, intellectual, poetic.
4. Accuracy: Ensure complete factual accuracy for this specific title.

Respond with ONLY the description text. No titles, no intro."""

def force_enrich():
    if not os.path.exists(DB_PATH):
        print(f"ERROR: Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Select books that are too short (< 200 chars)
    cursor.execute("SELECT id, title, author FROM book WHERE length(description) < 200 OR description IS NULL")
    books = cursor.fetchall()
    
    print(f"Found {len(books)} books needing enrichment.")
    
    for bib_id, title, author in books:
        success = False
        retries = 0
        while not success and retries < 3:
            print(f"Enriching: {title} (Attempt {retries + 1})...")
            try:
                response = client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=PROMPT_TEMPLATE.format(title=title, author=author)
                )
                desc = response.text.strip()
                if desc and len(desc) > 200:
                    cursor.execute("UPDATE book SET description = ? WHERE id = ?", (desc, bib_id))
                    conn.commit()
                    print(f"   Saved {len(desc)} characters.")
                    success = True
                else:
                    print(f"   Warning: Response too short for {title}")
                    success = True # Don't retry short responses
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    print("   Rate limit hit. Sleeping for 65s...")
                    time.sleep(65)
                    retries += 1
                else:
                    print(f"   Error: {e}")
                    success = True # Fatal error for this book
        
        time.sleep(2) # Normal API Safety

    conn.close()
    print("ENRICHMENT_PROCESS_COMPLETE")

if __name__ == "__main__":
    force_enrich()
