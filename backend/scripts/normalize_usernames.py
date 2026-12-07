from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app import models


def normalize():
    db = SessionLocal()
    print("--- Normalizing usernames to lowercase ---")

    users = db.query(models.User).all()
    count = 0

    for user in users:
        lower_name = user.username.strip().lower()
        if user.username != lower_name:
            # Check whether changing the username would cause a conflict
            # (Rare, but important if both 'Rafael' and 'rafael' exist)
            exists = (
                db.query(models.User)
                .filter(
                    models.User.username == lower_name,
                    models.User.id != user.id,
                )
                .first()
            )

            if not exists:
                print(f"Updating: {user.username} -> {lower_name}")
                user.username = lower_name
                count += 1
            else:
                print(
                    f"⚠️ CONFLICT: Could not normalize '{user.username}' because '{lower_name}' already exists."
                )

    db.commit()
    print(f"--- Completed! {count} users updated. ---")
    db.close()


if __name__ == "__main__":
    normalize()
