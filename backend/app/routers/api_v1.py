from fastapi import APIRouter, Depends

from .. import models, schemas
from ..deps import get_user_by_api_key

router = APIRouter(prefix="/api/v1", tags=["External API"])


@router.get("/ping")
def external_ping(user: models.User = Depends(get_user_by_api_key)):
    """Endpoint de exemplo protegido por X-API-Key."""
    return {"status": "ok", "authenticated_as": user.username}


@router.get("/me", response_model=schemas.UserResponse)
def external_me(user: models.User = Depends(get_user_by_api_key)):
    """Retorna os dados do usuário autenticado via X-API-Key."""
    return user
