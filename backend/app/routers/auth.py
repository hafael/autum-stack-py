from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core import security
from ..core.config import settings
from ..core.i18n import t
from ..core.rate_limit import rate_limit_auth
from ..core.security_utils import validate_image_file, get_secure_filename
from ..deps import get_db, get_current_user
from ..repositories.user_repository import user_repository
from ..services.auth_service import AuthService
from ..services.storage_service import get_storage_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service(user_repo=Depends(lambda: user_repository)):
    return AuthService(user_repo)


@router.post(
    "/register",
    response_model=schemas.UserResponse,
    dependencies=[Depends(rate_limit_auth("register"))],
)
def register(
    user: schemas.UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    return service.register_user(db, user, background_tasks)


@router.get("/verify-email")
def verify_email(
    token: str,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    msg = service.verify_email(db, token)
    return {"message": msg}


@router.post(
    "/resend-verification",
    dependencies=[Depends(rate_limit_auth("resend_verification"))],
)
def resend_verification(
    request: schemas.ResendVerificationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.resend_verification(db, request.email, background_tasks)
    return {"message": t("auth.verification_sent")}


@router.post(
    "/forgot-password",
    dependencies=[Depends(rate_limit_auth("forgot_password"))],
)
def forgot_password(
    request: schemas.ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.request_password_recovery(db, request.email, background_tasks)
    return {
        "message": t("auth.password_recovery_sent")
    }


@router.post("/reset-password")
def reset_password(
    request: schemas.ResetPasswordRequest,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.reset_password(db, request.token, request.new_password)
    return {"message": t("auth.password_updated")}


@router.post(
    "/login",
    response_model=schemas.Token,
    dependencies=[Depends(rate_limit_auth("login"))],
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    remember: bool = Form(False),
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    user = service.authenticate(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=t("auth.invalid_credentials"),
            headers={"WWW-Authenticate": "Bearer"},
        )

    if settings.REQUIRE_EMAIL_VERIFICATION and not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t("auth.email_not_verified"),
        )

    user.last_login = datetime.utcnow()
    db.commit()

    return service.issue_tokens(db, user, remember)


@router.post("/refresh", response_model=schemas.Token)
def refresh_token(
    request: schemas.RefreshTokenRequest,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    return service.refresh_tokens(db, request.refresh_token)


@router.post("/logout")
def logout(
    request: schemas.LogoutRequest = schemas.LogoutRequest(),
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.revoke_refresh_token(db, request.refresh_token)
    return {"message": t("auth.logged_out")}


@router.get("/me", response_model=schemas.UserResponse)
def read_user_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=schemas.UserResponse)
async def update_user_profile(
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    update_data = user_update.model_dump(exclude_unset=True)

    if (
        "username" in update_data
        and update_data["username"].lower() != current_user.username.lower()
    ):
        if user_repository.get_by_username(db, update_data["username"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("auth.username_in_use"),
            )

    if "password" in update_data:
        new_password = update_data.pop("password")
        if new_password:
            current_user.password_hash = security.get_password_hash(new_password)

    user_repository.update(db, db_obj=current_user, obj_in=update_data)
    return current_user


@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    file_content = await validate_image_file(file, max_size_mb=5)
    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = get_secure_filename(file.filename or "avatar", ext)
    storage = get_storage_service()
    url = storage.save(f"avatars/{filename}", file_content, content_type=file.content_type)

    current_user.avatar_url = url
    db.commit()
    return {"url": url}


# --- API KEY MANAGEMENT ---


@router.post("/api-keys", response_model=schemas.APIKeyCreatedResponse)
def create_api_key(
    key_in: schemas.APIKeyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    raw_key = security.generate_api_key()
    prefix = security.get_api_key_prefix(raw_key)
    hashed_key = security.get_password_hash(raw_key)

    db_key = models.APIKey(
        user_id=current_user.id,
        name=key_in.name,
        prefix=prefix,
        hashed_key=hashed_key,
    )
    db.add(db_key)
    db.commit()
    db.refresh(db_key)

    return schemas.APIKeyCreatedResponse(
        id=db_key.id,
        name=db_key.name,
        prefix=db_key.prefix,
        last_used_at=db_key.last_used_at,
        created_at=db_key.created_at,
        raw_key=raw_key,
    )


@router.get("/api-keys", response_model=List[schemas.APIKeyResponse])
def list_api_keys(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.APIKey)
        .filter(models.APIKey.user_id == current_user.id)
        .all()
    )


@router.delete("/api-keys/{key_id}")
def delete_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    db_key = (
        db.query(models.APIKey)
        .filter(
            models.APIKey.id == key_id,
            models.APIKey.user_id == current_user.id,
        )
        .first()
    )

    if not db_key:
        raise HTTPException(status_code=404, detail=t("auth.api_key_not_found"))

    db.delete(db_key)
    db.commit()
    return {"message": t("auth.api_key_revoked")}
