from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from .base import BaseRepository
from ..models import User
from ..schemas import UserCreate, UserUpdate

class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(func.lower(User.username) == username.lower()).first()

    def get_by_referral_code(self, db: Session, code: str) -> Optional[User]:
        return db.query(User).filter(User.referral_code == code).first()

user_repository = UserRepository()
