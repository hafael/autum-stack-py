import os
import sqlalchemy as sa
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .deps import get_db
from .routers import auth, admin, api_v1
from .core.config import settings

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


@app.get("/", tags=["System"])
def read_root():
    return {"message": f"Bem-vindo à API do {settings.PROJECT_NAME}!"}
