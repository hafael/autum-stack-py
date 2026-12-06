from datetime import datetime, timedelta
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
        verify_token = security.create_email_verification_token(db_user.email)
        verify_link = f"{settings.FRONTEND_URL.rstrip('/')}/verify-email?token={verify_token}"
        background_tasks.add_task(
            EmailService.send_verification_email,
            db_user.email,
            db_user.username,
            verify_link,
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
    ) -> dict[str, str]:
        expires = timedelta(days=30) if remember else None
        access_token = security.create_access_token(
            subject=user.username, expires_delta=expires
        )
        return {"access_token": access_token, "token_type": "bearer"}

    def issue_tokens(
        self, db: Session, user: models.User, remember: bool = False
    ) -> dict[str, str]:
        access_token = security.create_access_token(subject=user.username)
        raw_refresh = security.generate_refresh_token()
        ttl_days = (
            settings.REFRESH_TOKEN_REMEMBER_DAYS
            if remember
            else settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        db_refresh = models.RefreshToken(
            user_id=user.id,
            token_hash=security.hash_token(raw_refresh),
            expires_at=datetime.utcnow() + timedelta(days=ttl_days),
        )
        db.add(db_refresh)
        db.commit()
        return {
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "token_type": "bearer",
        }

    def refresh_tokens(self, db: Session, raw_refresh_token: str) -> dict[str, str]:
        token_hash = security.hash_token(raw_refresh_token)
        db_token = (
            db.query(models.RefreshToken)
            .filter(models.RefreshToken.token_hash == token_hash)
            .first()
        )
        if (
            not db_token
            or db_token.revoked_at is not None
            or db_token.expires_at <= datetime.utcnow()
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=t("auth.invalid_refresh_token"),
            )

        user = db_token.user
        db_token.revoked_at = datetime.utcnow()
        db.commit()

        return self.issue_tokens(db, user, remember=False)

    def revoke_refresh_token(self, db: Session, raw_refresh_token: Optional[str]) -> None:
        if not raw_refresh_token:
            return
        token_hash = security.hash_token(raw_refresh_token)
        db_token = (
            db.query(models.RefreshToken)
            .filter(
                models.RefreshToken.token_hash == token_hash,
                models.RefreshToken.revoked_at.is_(None),
            )
            .first()
        )
        if db_token:
            db_token.revoked_at = datetime.utcnow()
            db.commit()

    def verify_email(self, db: Session, token: str) -> str:
        email = security.verify_email_verification_token(token)
        if not email:
            raise HTTPException(status_code=400, detail=t("auth.invalid_or_expired_token"))

        user = self.user_repo.get_by_email(db, email)
        if not user:
            raise HTTPException(status_code=404, detail=t("auth.user_not_found"))

        if user.is_verified:
            return t("auth.email_already_verified")

        user.is_verified = True
        user.email_verified_at = datetime.utcnow()
        db.commit()
        return t("auth.email_verified")

    def resend_verification(
        self, db: Session, email: str, background_tasks: BackgroundTasks
    ) -> None:
        user = self.user_repo.get_by_email(db, email)
        if not user or user.is_verified:
            return

        verify_token = security.create_email_verification_token(user.email)
        verify_link = f"{settings.FRONTEND_URL.rstrip('/')}/verify-email?token={verify_token}"
        background_tasks.add_task(
            EmailService.send_verification_email,
            user.email,
            user.username,
            verify_link,
            user.language,
        )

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
