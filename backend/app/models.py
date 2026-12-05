from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)

    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    language = Column(String, default="en", server_default="en", nullable=False)
    last_login = Column(DateTime, nullable=True)

    role = Column(String, default="user")  # "user", "admin", "superadmin"
    created_at = Column(DateTime, default=datetime.utcnow)

    api_keys = relationship(
        "APIKey", back_populates="user", cascade="all, delete-orphan"
    )


class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    prefix = Column(String(16), nullable=False)  # Visual identification (e.g. ak_live_...)
    hashed_key = Column(String, nullable=False)

    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="api_keys")
