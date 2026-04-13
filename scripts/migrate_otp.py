"""
Booksaw Boutique Script: migrate_otp.py
Auxiliary script or logic module.
"""
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DATABASE_URL")
if not db_url:
    print("Error: DATABASE_URL not found in .env")
    exit(1)

# Ensure postgresql:// is used instead of postgres:// if needed (SQLAlchemy 1.4+ requirement)
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

engine = create_engine(db_url)

commands = [
    'ALTER TABLE "user" ADD COLUMN IF NOT EXISTS email_verified BOOLEAN DEFAULT FALSE;',
    'ALTER TABLE "user" ADD COLUMN IF NOT EXISTS otp_code VARCHAR(10);',
    'ALTER TABLE "user" ADD COLUMN IF NOT EXISTS otp_expiry TIMESTAMP;',
    'ALTER TABLE "user" ADD COLUMN IF NOT EXISTS supabase_id VARCHAR(255);'
]

with engine.connect() as conn:
    for cmd in commands:
        try:
            conn.execute(text(cmd))
            # conn.commit() is handled by the connection block's context usually, 
            # but in modern SQLAlchemy we use connect().execution_options(autocommit=True) or explicit commit
            print(f"Executing: {cmd}")
        except Exception as e:
            print(f"Error executing {cmd}: {e}")
    # Final Commit
    from sqlalchemy import exc
    try:
        conn.commit()
    except:
        pass

print("Migration attempt complete.")
