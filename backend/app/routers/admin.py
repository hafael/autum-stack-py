from datetime import datetime, timedelta
from typing import Optional

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, schemas
from ..deps import get_db, get_current_superadmin

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users/metrics", response_model=schemas.UserMetricsResponse)
def get_users_metrics(
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_superadmin),
):
    total_users = db.query(models.User).count()

    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    active_users_7d = (
        db.query(models.User)
        .filter(
            sa.or_(
                models.User.last_login >= seven_days_ago,
                models.User.created_at >= seven_days_ago,
            )
        )
        .count()
    )

    total_api_keys = db.query(models.APIKey).count()

    top_locations_query = (
        db.query(
            models.User.city,
            models.User.state,
            func.count(models.User.id).label("count"),
        )
        .filter(models.User.city.isnot(None))
        .group_by(models.User.city, models.User.state)
        .order_by(sa.desc("count"))
        .limit(5)
        .all()
    )

    top_locations = [
        {"city": loc.city, "state": loc.state, "count": loc.count}
        for loc in top_locations_query
    ]

    return {
        "total_users": total_users,
        "active_users_7d": active_users_7d,
        "total_api_keys": total_api_keys,
        "top_locations": top_locations,
    }


@router.get("/users", response_model=schemas.UserPaginationResponse)
def list_users(
    page: int = 1,
    size: int = 10,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_superadmin),
):
    query = db.query(models.User)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            sa.or_(
                models.User.username.ilike(search_term),
                models.User.email.ilike(search_term),
                models.User.full_name.ilike(search_term),
            )
        )

    total = query.count()
    pages = (total + size - 1) // size if size > 0 else 0
    users = (
        query.order_by(models.User.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    results = []
    for user in users:
        key_count = (
            db.query(models.APIKey).filter(models.APIKey.user_id == user.id).count()
        )
        user_dict = user.__dict__.copy()
        user_dict["api_key_count"] = key_count
        results.append(user_dict)

    return {
        "items": results,
        "total": total,
        "page": page,
        "size": size,
        "pages": pages,
    }


@router.get("/users/{user_id}", response_model=schemas.UserDetailAdminResponse)
def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_superadmin),
):
    u = db.query(models.User).filter(models.User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    api_key_count = (
        db.query(models.APIKey).filter(models.APIKey.user_id == u.id).count()
    )

    return {
        **u.__dict__,
        "api_key_count": api_key_count,
        "stats": {"last_login": u.last_login},
    }


@router.post("/users/{user_id}/role", response_model=schemas.UserResponse)
def update_user_role(
    user_id: int,
    role_update: schemas.UserRoleUpdate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_superadmin),
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    if user.role == "superadmin":
        raise HTTPException(
            status_code=400,
            detail="Não é possível alterar o papel de um super-administrador",
        )

    if role_update.role not in ["user", "admin"]:
        raise HTTPException(
            status_code=400, detail="Papel inválido. Use 'user' ou 'admin'"
        )

    user.role = role_update.role
    db.commit()
    db.refresh(user)
    return user
