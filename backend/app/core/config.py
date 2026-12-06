import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega .env apenas se ele existir (útil para desenvolvimento local)
load_dotenv()

DEFAULT_SECRET_KEY = "sua_chave_secreta_super_segura"


def _default_log_dir() -> str:
    backend_root = Path(__file__).resolve().parents[2]
    if backend_root.name == "backend":
        return str(backend_root.parent / "logs")
    return str(backend_root / "logs")


class Settings:
    ENV: str = os.getenv("ENV", "development")
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "App Boilerplate")
    DOMAIN: str = os.getenv("DOMAIN", "localhost")
    FRONTEND_URL: str = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5173" if DOMAIN == "localhost" else f"https://{DOMAIN}",
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", DEFAULT_SECRET_KEY)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 Horas
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    REFRESH_TOKEN_REMEMBER_DAYS: int = int(os.getenv("REFRESH_TOKEN_REMEMBER_DAYS", "30"))
    REQUIRE_EMAIL_VERIFICATION: bool = os.getenv("REQUIRE_EMAIL_VERIFICATION", "false").lower() == "true"
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_AUTH_MAX_REQUESTS: int = int(os.getenv("RATE_LIMIT_AUTH_MAX_REQUESTS", "20"))
    RATE_LIMIT_AUTH_WINDOW_SECONDS: int = int(os.getenv("RATE_LIMIT_AUTH_WINDOW_SECONDS", "60"))
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin")
    SUPERADMIN_PASSWORD: str = os.getenv("SUPERADMIN_PASSWORD", "superadmin")

    # Storage
    STORAGE_DRIVER: str = os.getenv("STORAGE_DRIVER", "local")
    STORAGE_LOCAL_DIR: str = os.getenv("STORAGE_LOCAL_DIR", "uploads")
    STORAGE_LOCAL_BASE_URL: str = os.getenv("STORAGE_LOCAL_BASE_URL", "/static")
    STORAGE_S3_BUCKET: str = os.getenv("STORAGE_S3_BUCKET", "")
    STORAGE_S3_REGION: str = os.getenv("STORAGE_S3_REGION", "us-east-1")
    STORAGE_S3_ENDPOINT_URL: str = os.getenv("STORAGE_S3_ENDPOINT_URL", "")
    STORAGE_S3_PUBLIC_URL: str = os.getenv("STORAGE_S3_PUBLIC_URL", "")
    STORAGE_GCS_BUCKET: str = os.getenv("STORAGE_GCS_BUCKET", "")
    STORAGE_GCS_PUBLIC_URL: str = os.getenv("STORAGE_GCS_PUBLIC_URL", "")

    # Observability
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "json")
    LOG_DIR: str = os.getenv("LOG_DIR", _default_log_dir())
    LOG_TO_FILE: bool = os.getenv("LOG_TO_FILE", "true").lower() == "true"
    LOG_BACKUP_COUNT: int = int(os.getenv("LOG_BACKUP_COUNT", "14"))
    SENTRY_DSN: str = os.getenv("SENTRY_DSN", "")
    SENTRY_TRACES_SAMPLE_RATE: float = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1"))

    # Async Queue / Redis (optional)
    REDIS_URL: str = os.getenv("REDIS_URL", "")

    def validate(self):
        is_default_secret = not self.SECRET_KEY or self.SECRET_KEY == DEFAULT_SECRET_KEY
        if is_default_secret:
            if self.ENV.lower() == "production":
                raise RuntimeError(
                    "SECRET_KEY must be configured with a secure value in production!"
                )
            print("⚠️ AVISO: Usando SECRET_KEY padrão! Configure no seu .env")


settings = Settings()
settings.validate()
