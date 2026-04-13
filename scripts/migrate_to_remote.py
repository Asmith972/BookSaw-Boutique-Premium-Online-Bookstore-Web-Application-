"""
Booksaw Boutique Script: migrate_to_remote.py
Auxiliary script or logic module.
"""
import os
import sqlite3
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load local environment
load_dotenv()

def migrate():
    """
    Transfers data from a local SQLite format into a production Postgres/Supabase DB.
    Iterates securely over 'user', 'book', 'review', etc. without ORM overhead.
    """
    # 1. SETUP CONNECTIONS
    sqlite_uri = "sqlite:///booksaw.db"
    
    # IMPORTANT: USER MUST PROVIDE THIS IN .env OR AS ARGUMENT
    remote_uri = os.getenv('DATABASE_URL')
    
    if not remote_uri or remote_uri.startswith('sqlite'):
        print("Error: DATABASE_URL not found in .env or is still pointing to SQLite.")
        print("Please set your Supabase/Neon connection string in .env first.")
        return

    # Fix for SQLAlchemy postgres prefix
    if remote_uri.startswith('postgres://'):
        remote_uri = remote_uri.replace('postgres://', 'postgresql://', 1)

    print(f"Connecting to Local SQLite: {sqlite_uri}")
    print(f"Connecting to Remote Postgres...")
    
    local_engine = create_engine(sqlite_uri)
    remote_engine = create_engine(remote_uri)
    
    # 2. CREATE TABLES ON REMOTE
    from models import db
    # We use a dummy Flask app to initialize models
    from flask import Flask
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = remote_uri
    db.init_app(app)
    
    with app.app_context():
        print("Creating tables on remote database...")
        db.create_all()
        print("Tables created successfully.")

    # 3. TRANSFER DATA (Table by Table)
    metadata = MetaData()
    metadata.reflect(bind=local_engine)
    
    # TABLES to migrate in order (dependency check)
    # Order: User, Book, Review, CartItem, Order, OrderItem, Wishlist
    tables_to_migrate = ['user', 'book', 'review', 'cart_item', 'orders', 'order_item', 'wishlist']
    
    for table_name in tables_to_migrate:
        if table_name not in metadata.tables:
            print(f"Skipping {table_name} (not found in local DB)")
            continue
            
        print(f"Migrating table: {table_name}...")
        table = metadata.tables[table_name]
        
        # Read local data
        with local_engine.connect() as conn:
            data = conn.execute(table.select()).fetchall()
            
        if not data:
            print(f"  - No data in {table_name}. Skipping rows.")
            continue
            
        # Convert to list of dicts
        rows = [dict(row._mapping) for row in data]
        
        # Insert into remote
        with remote_engine.connect() as conn:
            # We use core insert to avoid ORM overhead for migrations
            conn.execute(table.insert(), rows)
            conn.commit()
            
        print(f"  - Successfully migrated {len(rows)} rows to {table_name}.")

    print("\n--- MIGRATION COMPLETE ---")
    print("Your data is now online and ready for Firebase!")

if __name__ == "__main__":
    migrate()
