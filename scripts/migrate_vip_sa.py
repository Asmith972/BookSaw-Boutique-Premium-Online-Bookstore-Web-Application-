"""
Booksaw Boutique Script: migrate_vip_sa.py
Auxiliary script or logic module.
"""
from app import app, db
from sqlalchemy import text

def migrate():
    with app.app_context():
        print("Migrating User table...")
        
        try:
            db.session.execute(text("ALTER TABLE \"user\" ADD COLUMN vip_points INTEGER DEFAULT 0;"))
            print("Added vip_points.")
        except Exception as e:
            print("Notice:", e)
            db.session.rollback()

        try:
            db.session.execute(text("ALTER TABLE \"user\" ADD COLUMN vip_tier VARCHAR(50) DEFAULT 'Bronze Reader';"))
            print("Added vip_tier.")
        except Exception as e:
            print("Notice:", e)
            db.session.rollback()

        db.session.commit()
        print("Migration complete!")

if __name__ == "__main__":
    migrate()
