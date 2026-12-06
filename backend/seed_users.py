import random

from autum.security.password import get_password_hash

from app import models
from app.database import SessionLocal


def seed_users(count: int = 20, db_session=None):
    """Seed sample international users for development and testing."""
    db = db_session or SessionLocal()
    should_close = db_session is None

    first_names = [
        "Liam", "Emma", "Noah", "Olivia", "Ethan",
        "Sophia", "Lucas", "Mia", "Mateo", "Ava",
        "Elena", "Kenji", "Priya", "Daniel", "Chloe",
        "Marcus", "Hana", "Gabriel", "Sofia", "Julian",
    ]
    last_names = [
        "Smith", "Johnson", "Garcia", "Mueller", "Tanaka",
        "Patel", "Silva", "Dubois", "Rossi", "Kim",
        "Anderson", "Martinez", "Weber", "Sato", "Brown",
        "Lopez", "Taylor", "Martin", "Lee", "Wilson",
    ]
    location_data = [
        ("CA", "San Francisco"),
        ("NY", "New York"),
        ("TX", "Austin"),
        ("ON", "Toronto"),
        ("LDN", "London"),
        ("BE", "Berlin"),
        ("IDF", "Paris"),
        ("MD", "Madrid"),
        ("TYO", "Tokyo"),
        ("NSW", "Sydney"),
        ("SP", "Sao Paulo"),
        ("SG", "Singapore"),
        ("NH", "Amsterdam"),
        ("ZH", "Zurich"),
        ("MH", "Mumbai"),
        ("SL", "Seoul"),
        ("DU", "Dublin"),
        ("RM", "Rome"),
        ("ST", "Stockholm"),
        ("WA", "Seattle"),
    ]

    prefixes = [
        "cloud", "dev", "pixel", "nova", "hyper",
        "core", "swift", "alpha", "prime", "next",
        "cyber", "orbit", "delta", "pulse", "spark",
        "nexus", "astro", "vibe", "atlas", "zen",
    ]
    suffixes = [
        "builder", "coder", "maker", "pilot", "craft",
        "forge", "stack", "labs", "node", "flow",
        "wave", "sync", "grid", "hub", "edge",
        "works", "studio", "mind", "scale", "ops",
    ]

    print(f"Seeding {count} sample international users...")

    try:
        for i in range(count):
            fname = first_names[i % len(first_names)]
            lname = last_names[(i * 3) % len(last_names)]

            prefix = random.choice(prefixes)
            suffix = random.choice(suffixes)
            username = f"{prefix}_{suffix}_{random.randint(100, 999)}".lower()
            email = f"{username}@example.com"
            state, city = location_data[i % len(location_data)]

            existing = (
                db.query(models.User)
                .filter((models.User.username == username) | (models.User.email == email))
                .first()
            )
            if existing:
                continue

            user = models.User(
                username=username,
                email=email,
                password_hash=get_password_hash("password123"),
                full_name=f"{fname} {lname}",
                state=state,
                city=city,
                language="en",
                avatar_url=None,
                role="user",
                is_verified=True,
            )
            db.add(user)

        db.commit()
        print("User seed completed successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding users: {e}")
        raise
    finally:
        if should_close:
            db.close()


if __name__ == "__main__":
    seed_users()
