from sqlalchemy.orm import declarative_base

from autum.auth.models import (
    AbstractUserMixin,
    APIKeyMixin,
    AuditLogMixin,
    RefreshTokenMixin,
)

Base = declarative_base()


class User(AbstractUserMixin, Base):
    __tablename__ = "users"


class APIKey(APIKeyMixin, Base):
    __tablename__ = "api_keys"


class RefreshToken(RefreshTokenMixin, Base):
    __tablename__ = "refresh_tokens"


class AuditLog(AuditLogMixin, Base):
    __tablename__ = "audit_logs"
