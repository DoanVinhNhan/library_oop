"""
Database Migration: Add Extended Fields to Biblio Table

Run this script to add new columns to the biblios table.
Execute: python migrate_biblio_fields.py
"""

from app import create_app, db

def migrate():
    app = create_app()
    with app.app_context():
        print("Starting migration: Adding extended fields to biblios table...")
        
        try:
            # Add new columns using raw SQL
            with db.engine.connect() as conn:
                # Check if columns already exist (SQLite compatible)
                result = conn.execute(db.text("PRAGMA table_info(biblios)"))
                columns = [row[1] for row in result.fetchall()]
                
                if 'description' in columns:
                    print("✓ Columns already exist. Skipping migration.")
                    return
                
                print("Adding new columns...")
                
                # SQLite doesn't support multiple ALTER TABLE in one statement
                # Also doesn't support DEFAULT with timestamp or ON UPDATE
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN description TEXT"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN language VARCHAR(50) DEFAULT 'Vietnamese'"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN pages INTEGER"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN category VARCHAR(100)"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN cover_image_url VARCHAR(500)"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN edition VARCHAR(50)"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN created_at TIMESTAMP"))
                conn.execute(db.text("ALTER TABLE biblios ADD COLUMN updated_at TIMESTAMP"))
                
                conn.commit()
                
            print("✓ Migration completed successfully!")
            print("✓ Added columns: description, language, pages, category, cover_image_url, edition, created_at, updated_at")
            
        except Exception as e:
            print(f"✗ Migration failed: {str(e)}")
            raise

if __name__ == '__main__':
    migrate()
