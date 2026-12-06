import asyncio
import pytest

from autum.config import DEFAULT_SECRET_KEY
from autum.security import password as security

from app import models
from app.core.config import Settings
from master_seed import run_seed


def test_settings_validate_fails_fast_in_production():
    prod_settings = Settings()
    prod_settings.ENV = "production"
    prod_settings.SECRET_KEY = DEFAULT_SECRET_KEY

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        prod_settings.validate()

    # Too short SECRET_KEY (< 32 chars)
    prod_settings.SECRET_KEY = "short_secret_key"
    with pytest.raises(RuntimeError, match="32 characters"):
        prod_settings.validate()

    # Default admin/superadmin passwords rejected in production
    prod_settings.SECRET_KEY = "a_very_strong_random_secret_key_over_32_chars"
    prod_settings.ADMIN_PASSWORD = "admin"
    with pytest.raises(RuntimeError, match="ADMIN_PASSWORD"):
        prod_settings.validate()

    prod_settings.ADMIN_PASSWORD = "StrongAdminPassword123!"
    prod_settings.SUPERADMIN_PASSWORD = "StrongSuperPassword123!"
    prod_settings.validate()


def test_master_seed_does_not_overwrite_existing_passwords(db):
    # Ensure initial seed creates users
    asyncio.run(run_seed(reset_passwords=False, db_session=db))

    admin = db.query(models.User).filter(models.User.username == "admin").first()
    assert admin is not None

    # Simulate admin changing their password in production
    custom_hash = security.get_password_hash("my_custom_password_123")
    admin.password_hash = custom_hash
    db.commit()

    # Re-running seed without --reset-passwords must preserve custom password
    asyncio.run(run_seed(reset_passwords=False, db_session=db))
    db.refresh(admin)
    assert security.verify_password("my_custom_password_123", admin.password_hash)

    # Re-running seed WITH --reset-passwords resets it from settings
    asyncio.run(run_seed(reset_passwords=True, db_session=db))
    db.refresh(admin)
    assert not security.verify_password("my_custom_password_123", admin.password_hash)
    assert admin.full_name == "System Administrator"

    superadmin = db.query(models.User).filter(models.User.username == "superadmin").first()
    assert superadmin is not None
    assert superadmin.full_name == "Super Administrator"


def test_seed_users_creates_international_users(db):
    from seed_users import seed_users

    before_count = db.query(models.User).filter(models.User.role == "user").count()
    seed_users(count=5, db_session=db)
    users = db.query(models.User).filter(models.User.role == "user").all()
    assert len(users) == before_count + 5
    assert all(u.email.endswith("@example.com") for u in users[-5:])
    assert all(u.city and u.state for u in users[-5:])


def test_database_url_normalization_and_engine_options():
    from autum.database import create_db_engine, normalize_database_url

    assert (
        normalize_database_url("mysql://user:pass@localhost:3306/app")
        == "mysql+pymysql://user:pass@localhost:3306/app"
    )
    assert (
        normalize_database_url("mariadb://user:pass@localhost:3306/app")
        == "mysql+pymysql://user:pass@localhost:3306/app"
    )
    assert (
        normalize_database_url("postgresql://user:pass@localhost:5432/app")
        == "postgresql://user:pass@localhost:5432/app"
    )

    sqlite_engine = create_db_engine("sqlite:///:memory:")
    assert sqlite_engine.dialect.name == "sqlite"
