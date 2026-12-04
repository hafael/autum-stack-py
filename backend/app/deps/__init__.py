from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from ..database import SessionLocal
from .. import models, schemas
from ..core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

async def get_current_user(
    db: Session = Depends(get_db), 
    token: str = Depends(oauth2_scheme)
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_admin(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    if current_user.role not in ["admin", "superadmin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem realizar esta ação"
        )
    return current_user

async def get_current_superadmin(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    if current_user.role != "superadmin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas super-administradores podem realizar esta ação"
        )
    return current_user

async def get_user_by_api_key(
    db: Session = Depends(get_db),
    api_key: str = Depends(api_key_header)
) -> models.User:
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Chave de API ausente",
            headers={"WWW-Authenticate": "X-API-Key"}
        )
        
    from ..core import security
    try:
        prefix = security.get_api_key_prefix(api_key)
    except Exception:
        raise HTTPException(status_code=401, detail="Formato de chave de API inválido")
    
    # Efficiently find candidate keys by prefix
    db_keys = db.query(models.APIKey).filter(models.APIKey.prefix == prefix).all()
    
    for db_key in db_keys:
        if security.verify_password(api_key, db_key.hashed_key):
            # Update last used timestamp
            db_key.last_used_at = datetime.utcnow()
            db.commit()
            return db_key.user
            
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Chave de API inválida",
        headers={"WWW-Authenticate": "X-API-Key"}
    )
