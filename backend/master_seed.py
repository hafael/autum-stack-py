import argparse
import asyncio
import os
import sys

# Add current directory to path for local module imports
sys.path.append(os.getcwd())

from autum.security import password as security

from app import models
from app.core.config import settings
from app.database import SessionLocal


async def run_seed(reset_passwords: bool = False, db_session=None):
    db = db_session or SessionLocal()
    should_close = db_session is None
    try:
        print(f"--- STARTING MASTER SEED: {settings.PROJECT_NAME} ---")

        # 1. Create Superadmin User
        super_user = (
            db.query(models.User)
            .filter(models.User.username == "superadmin")
            .first()
        )
        if not super_user:
            super_user = models.User(
                username="superadmin",
                email="superadmin@example.com",
                password_hash=security.get_password_hash(settings.SUPERADMIN_PASSWORD),
                role="superadmin",
                full_name="Super Administrator",
                is_verified=True,
            )
            db.add(super_user)
            print("✔ Superadmin created.")
        elif reset_passwords:
            super_user.role = "superadmin"
            super_user.password_hash = security.get_password_hash(
                settings.SUPERADMIN_PASSWORD
            )
            print("✔ Superadmin password reset via --reset-passwords.")
        else:
            print("• Superadmin already exists; keeping current password.")

        # 2. Create Admin User
        admin_user = (
            db.query(models.User).filter(models.User.username == "admin").first()
        )
        if not admin_user:
            admin_user = models.User(
                username="admin",
                email="admin@example.com",
                password_hash=security.get_password_hash(settings.ADMIN_PASSWORD),
                role="admin",
                full_name="System Administrator",
                is_verified=True,
            )
            db.add(admin_user)
            print("✔ Admin created.")
        elif reset_passwords:
            admin_user.role = "admin"
            admin_user.password_hash = security.get_password_hash(
                settings.ADMIN_PASSWORD
            )
            print("✔ Admin password reset via --reset-passwords.")
        else:
            print("• Admin already exists; keeping current password.")

        db.commit()
        print("✔ Seed completed successfully!")

    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        raise
    finally:
        if should_close:
            db.close()


def main():
    parser = argparse.ArgumentParser(description="Seed initial admin users.")
    parser.add_argument(
        "--reset-passwords",
        action="store_true",
        help="Reset admin and superadmin passwords from environment variables.",
    )
    args = parser.parse_args()
    asyncio.run(run_seed(reset_passwords=args.reset_passwords))


if __name__ == "__main__":
    main()
