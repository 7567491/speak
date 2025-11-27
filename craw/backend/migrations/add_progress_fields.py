"""
Migration script to add progress tracking fields to analysis_tasks table
Run with: python3 migrations/add_progress_fields.py
"""
import sqlite3
from pathlib import Path

def migrate():
    """Add current_step and progress columns to analysis_tasks table"""
    db_path = Path("/home/speak/craw/data/competitor_analysis.db")

    if not db_path.exists():
        print(f"Database not found at {db_path}")
        return False

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(analysis_tasks)")
        columns = [row[1] for row in cursor.fetchall()]

        # Add current_step column
        if 'current_step' not in columns:
            print("Adding current_step column...")
            cursor.execute("""
                ALTER TABLE analysis_tasks
                ADD COLUMN current_step VARCHAR(200)
            """)
            print("✓ current_step column added")
        else:
            print("✓ current_step column already exists")

        # Add progress column
        if 'progress' not in columns:
            print("Adding progress column...")
            cursor.execute("""
                ALTER TABLE analysis_tasks
                ADD COLUMN progress INTEGER DEFAULT 0
            """)
            print("✓ progress column added")
        else:
            print("✓ progress column already exists")

        # Update existing rows to have 0 progress if NULL
        cursor.execute("""
            UPDATE analysis_tasks
            SET progress = 0
            WHERE progress IS NULL
        """)

        conn.commit()
        print("\n✅ Migration completed successfully!")
        return True

    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        conn.rollback()
        return False

    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
