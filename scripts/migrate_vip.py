"""
Booksaw Boutique Script: migrate_vip.py
Auxiliary script or logic module.
"""
import sqlite3

def migrate():
    print("Migrating User table to add VIP columns...")
    conn = sqlite3.connect('books.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN vip_points INTEGER DEFAULT 0;")
        print("Added vip_points.")
    except sqlite3.OperationalError as e:
        print(e)
        
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN vip_tier VARCHAR(50) DEFAULT 'Bronze Reader';")
        print("Added vip_tier.")
    except sqlite3.OperationalError as e:
        print(e)

    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()
