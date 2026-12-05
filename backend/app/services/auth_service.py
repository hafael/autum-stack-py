from datetime import timedelta
from typing import Optional

from fastapi import HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core import security
from ..core.config import settings
from ..core.i18n import get_current_locale, t
from ..repositories.user_repository import UserRepository, user_repository
from .email_service import EmailService


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def register_user(
        self,
        db: Session,
        user_in: schemas.UserCreate,
        background_tasks: BackgroundTasks,
    ) -> models.User:
        if self.user_repo.get_by_username(db, user_in.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("auth.username_already_registered"),
            )

        if self.user_repo.get_by_email(db, user_in.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("auth.email_already_registered"),
            )

        hashed_password = security.get_password_hash(user_in.password)
        user_language = user_in.language or get_current_locale()

        db_user = models.User(
            username=user_in.username,
            email=user_in.email,
            password_hash=hashed_password,
            language=user_language,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        background_tasks.add_task(
            EmailService.send_welcome_email,
            db_user.email,
            db_user.username,
            db_user.language,
        )
        return db_user

    def authenticate(
        self, db: Session, username: str, password: str
    ) -> Optional[models.User]:
        user = self.user_repo.get_by_username(db, username)
        if not user or not security.verify_password(password, user.password_hash):
            return None
        return user

    def create_login_token(
        self, user: models.User, remember: bool = False
    ) -> schemas.Token:
        expires = timedelta(days=30) if remember else None
        access_token = security.create_access_token(
            subject=user.username, expires_delta=expires
        )
        return {"access_token": access_token, "token_type": "bearer"}

    def request_password_recovery(
        self, db: Session, email: str, background_tasks: BackgroundTasks
    ):
        user = self.user_repo.get_by_email(db, email)
        if not user:
            return  # Silent fail for security

        token = security.create_access_token(
            subject=user.email, expires_delta=timedelta(hours=1)
        )
        reset_link = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?token={token}"
        background_tasks.add_task(
            EmailService.send_password_recovery_email,
            user.email,
            user.username,
            reset_link,
            user.language,
        )

    def reset_password(self, db: Session, token: str, new_password: str):
        email = security.verify_token(token)
        if not email:
            raise HTTPException(status_code=400, detail=t("auth.invalid_or_expired_token"))

        user = self.user_repo.get_by_email(db, email)
        if not user:
            raise HTTPException(status_code=404, detail=t("auth.user_not_found"))

        user.password_hash = security.get_password_hash(new_password)
        db.commit()


auth_service = AuthService(user_repository)
