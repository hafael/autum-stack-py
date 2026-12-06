from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
import re

from .core.i18n import is_supported_locale, t


def validate_username_rules(v: str) -> str:
    v = v.strip().lower()
    if len(v) < 4:
        raise ValueError(t("validation.username_min_length"))
    if len(v) > 20:
        raise ValueError(t("validation.username_max_length"))
    if not re.match(r"^[a-zA-Z0-9_]+$", v):
        raise ValueError(t("validation.username_chars"))
    if v.isdigit():
        raise ValueError(t("validation.username_digits_only"))
    return v


def validate_password_rules(v: str) -> str:
    if len(v) < 8:
        raise ValueError(t("validation.password_min_length"))
    return v


def validate_language_rule(v: Optional[str]) -> Optional[str]:
    if v is None:
        return v
    if not is_supported_locale(v):
        raise ValueError(t("auth.invalid_language", language=v))
    return v


class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str
    language: Optional[str] = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        return validate_username_rules(v)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return validate_password_rules(v)

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: Optional[str]) -> Optional[str]:
        return validate_language_rule(v)


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    full_name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    language: Optional[str] = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return validate_username_rules(v)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return v
        return validate_password_rules(v)

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: Optional[str]) -> Optional[str]:
        return validate_language_rule(v)


class UserResponse(UserBase):
    id: int
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    language: str = "en"
    is_verified: bool = False
    email_verified_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    role: str = "user"
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class TokenData(BaseModel):
    username: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        return validate_password_rules(v)


# Admin User Management Schemas
class LocationStat(BaseModel):
    city: str
    state: Optional[str] = None
    count: int


class UserMetricsResponse(BaseModel):
    total_users: int
    active_users_7d: int
    total_api_keys: int
    top_locations: List[LocationStat]


class UserAdminResponse(UserResponse):
    created_at: datetime
    api_key_count: Optional[int] = 0


class UserPaginationResponse(BaseModel):
    items: List[UserAdminResponse]
    total: int
    page: int
    size: int
    pages: int

    class Config:
        from_attributes = True


class UserRoleUpdate(BaseModel):
    role: str  # "user", "admin"


class UserStats(BaseModel):
    last_login: Optional[datetime] = None


class UserDetailAdminResponse(UserAdminResponse):
    stats: UserStats


# API Key Management Schemas
class APIKeyBase(BaseModel):
    name: str


class APIKeyCreate(APIKeyBase):
    pass


class APIKeyResponse(APIKeyBase):
    id: int
    prefix: str
    last_used_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class APIKeyCreatedResponse(APIKeyResponse):
    raw_key: str  # Returned only once
