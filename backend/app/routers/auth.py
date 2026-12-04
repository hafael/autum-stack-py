import os
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core import security
from ..core.security_utils import validate_image_file, get_secure_filename
from ..deps import get_db, get_current_user
from ..repositories.user_repository import user_repository
from ..services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service(user_repo=Depends(lambda: user_repository)):
    return AuthService(user_repo)


@router.post("/register", response_model=schemas.UserResponse)
def register(
    user: schemas.UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    return service.register_user(db, user, background_tasks)


@router.post("/forgot-password")
def forgot_password(
    request: schemas.ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.request_password_recovery(db, request.email, background_tasks)
    return {
        "message": "Se este e-mail estiver cadastrado, um link de recuperação será enviado."
    }


@router.post("/reset-password")
def reset_password(
    request: schemas.ResetPasswordRequest,
    db: Session = Depends(get_db),
    service: AuthService = Depends(get_auth_service),
):
    service.reset_password(db, request.token, request.new_password)
    return {"message": "Senha atualizada com sucesso!"}


@router.post("/login", response_model=schemas.Token)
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
            detail="Usuário ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user.last_login = datetime.utcnow()
    db.commit()

    return service.create_login_token(user, remember)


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
                detail="Este nome de usuário já está em uso",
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
    filename = get_secure_filename(file.filename, ext)
    filepath = os.path.join("uploads", "avatars", filename)

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as buffer:
        buffer.write(file_content)

    url = f"/static/avatars/{filename}"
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
        raise HTTPException(status_code=404, detail="Chave não encontrada")

    db.delete(db_key)
    db.commit()
    return {"message": "Chave revogada com sucesso"}
