"""
Booksaw Boutique Script: check_supabase.py
Auxiliary script or logic module.
"""
import os
from sqlalchemy import create_engine, inspect, text
from dotenv import load_dotenv

load_dotenv()
url = os.getenv('DATABASE_URL').replace('postgres://', 'postgresql://', 1)
engine = create_engine(url)
inspector = inspect(engine)

with engine.connect() as conn:
    for table_name in inspector.get_table_names():
        try:
            count = conn.execute(text(f'SELECT count(*) FROM "{table_name}"')).scalar()
            print(f"{table_name}: {count}")
        except Exception as e:
            print(f"{table_name}: Error {e}")
