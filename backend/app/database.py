import os

from autum.database import (  # noqa: F401
    Base,
    TimestampMixin,
    create_db_engine,
    get_db,
    init_db,
    normalize_database_url,
)

SQLALCHEMY_DATABASE_URL = normalize_database_url(
    os.getenv("DATABASE_URL", "postgresql://admin:secret@db:5432/autum_appname_db")
)

engine, SessionLocal = init_db(SQLALCHEMY_DATABASE_URL)
