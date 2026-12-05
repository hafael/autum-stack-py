import os
import sqlalchemy as sa
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .deps import get_db
from .routers import auth, admin, api_v1
from .core.config import settings
from .core.i18n import (
    DEFAULT_LOCALE,
    get_supported_locales,
    normalize_locale,
    reset_current_locale,
    set_current_locale,
    t,
)

app = FastAPI(title=settings.PROJECT_NAME)

# Diretório de uploads para servir avatares e arquivos estáticos
uploads_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads"
)
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=uploads_dir), name="static")

# CORS Configuration
allowed_origins = [
    "http://localhost:5173",
    "http://localhost:8000",
    settings.FRONTEND_URL,
    f"https://{settings.DOMAIN}",
    f"https://www.{settings.DOMAIN}",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys(allowed_origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def i18n_middleware(request: Request, call_next):
    accept_language = request.headers.get("Accept-Language")
    locale = normalize_locale(accept_language)
    token = set_current_locale(locale)
    try:
        response = await call_next(request)
        response.headers["Content-Language"] = locale
        return response
    finally:
        reset_current_locale(token)

# Incluir Roteadores
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(api_v1.router)


@app.get("/health", tags=["System"])
def healthcheck(db: Session = Depends(get_db)):
    try:
        db.execute(sa.text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "db": str(e)}


@app.get("/locales", tags=["System"])
def list_locales():
    return {
        "default": DEFAULT_LOCALE,
        "locales": get_supported_locales(),
    }


@app.get("/", tags=["System"])
def read_root():
    return {"message": t("system.welcome", project_name=settings.PROJECT_NAME)}
