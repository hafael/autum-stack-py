from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
import re


def validate_username_rules(v: str) -> str:
    v = v.strip().lower()
    if len(v) < 4:
        raise ValueError("O nome de usuário deve ter no mínimo 4 caracteres")
    if len(v) > 20:
        raise ValueError("O nome de usuário deve ter no máximo 20 caracteres")
    if not re.match(r"^[a-zA-Z0-9_]+$", v):
        raise ValueError("O nome de usuário só pode conter letras, números e underscores (_)")
    if v.isdigit():
        raise ValueError("O nome de usuário não pode conter apenas números")
    return v


class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        return validate_username_rules(v)


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    full_name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return validate_username_rules(v)


class UserResponse(UserBase):
    id: int
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    last_login: Optional[datetime] = None
    role: str = "user"
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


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
