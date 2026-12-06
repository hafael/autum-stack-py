import os
import time
import uuid
import sqlalchemy as sa
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .deps import get_db
from .routers import auth, admin, api_v1, logs
from .core.config import settings
from .core.logging import (
    configure_frontend_logging,
    configure_logging,
    init_sentry,
    request_id_ctx,
)
from .core.i18n import (
    DEFAULT_LOCALE,
    get_supported_locales,
    normalize_locale,
    reset_current_locale,
    set_current_locale,
    t,
)

logger = configure_logging(
    level=settings.LOG_LEVEL,
    log_format=settings.LOG_FORMAT,
    log_dir=settings.LOG_DIR,
    log_to_file=settings.LOG_TO_FILE,
    backup_count=settings.LOG_BACKUP_COUNT,
)
configure_frontend_logging(
    level=settings.LOG_LEVEL,
    log_format=settings.LOG_FORMAT,
    log_dir=settings.LOG_DIR,
    log_to_file=settings.LOG_TO_FILE,
    backup_count=settings.LOG_BACKUP_COUNT,
)
init_sentry(
    dsn=settings.SENTRY_DSN,
    environment=settings.ENV,
    traces_sample_rate=settings.SENTRY_TRACES_SAMPLE_RATE,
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
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept-Language", "X-API-Key"],
)


@app.middleware("http")
async def i18n_and_security_headers_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    req_id_token = request_id_ctx.set(request_id)
    start_time = time.perf_counter()

    accept_language = request.headers.get("Accept-Language")
    locale = normalize_locale(accept_language)
    locale_token = set_current_locale(locale)
    try:
        response = await call_next(request)
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        response.headers["Content-Language"] = locale
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        logger.info(
            "HTTP request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": latency_ms,
            },
        )
        return response
    finally:
        reset_current_locale(locale_token)
        request_id_ctx.reset(req_id_token)

# Incluir Roteadores
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(api_v1.router)
app.include_router(logs.router)
# [autum:routers]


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
