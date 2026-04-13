"""
Booksaw Boutique Script: diag_db.py
Auxiliary script or logic module.
"""
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv("DATABASE_URL")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

engine = create_engine(db_url)

with engine.connect() as conn:
    # List columns for table "user"
    result = conn.execute(text("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'user'
    """))
    print("Columns in 'user' table:")
    for row in result:
        print(f"- {row[0]}: {row[1]}")

    # Also check if there's an "users" table or similar typo
    result = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"))
    print("\nAll tables in 'public' schema:")
    for row in result:
        print(f"- {row[0]}")
