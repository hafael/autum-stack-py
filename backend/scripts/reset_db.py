from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from app.database import SessionLocal, engine
from app.models import Base


def reset_db():
    print("--- STARTING DATABASE RESET ---")
    db = SessionLocal()
    try:
        # 1. Drop all tables managed by SQLAlchemy models
        # Note: This does not drop the alembic_version table
        print("Dropping known tables...")
        Base.metadata.drop_all(bind=engine)

        # 2. Drop alembic_version manually to ensure a clean state
        print("Clearing migration metadata...")
        db.execute(text("DROP TABLE IF EXISTS alembic_version"))
        db.commit()

        print("✔ Database cleared successfully!")
        print("\nNext steps:")
        print("1. Run migrations: alembic upgrade head")
        print("2. Run the desired seed scripts.")

    except Exception as e:
        print(f"❌ Error resetting database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    force = "--force" in sys.argv
    if force:
        reset_db()
    else:
        try:
            confirm = input("This will delete ALL data. Are you sure? (y/N): ")
            if confirm.lower() == "y":
                reset_db()
            else:
                print("Operation cancelled.")
        except EOFError:
            print("Error: Unable to read user input. Use --force to reset from a script.")
            sys.exit(1)
