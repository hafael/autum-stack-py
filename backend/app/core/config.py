import os
from dotenv import load_dotenv

# Carrega .env apenas se ele existir (útil para desenvolvimento local)
load_dotenv()


class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "App Boilerplate")
    DOMAIN: str = os.getenv("DOMAIN", "localhost")
    FRONTEND_URL: str = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5173" if DOMAIN == "localhost" else f"https://{DOMAIN}",
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sua_chave_secreta_super_segura")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 Horas
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin")
    SUPERADMIN_PASSWORD: str = os.getenv("SUPERADMIN_PASSWORD", "superadmin")

    def validate(self):
        if self.SECRET_KEY == "sua_chave_secreta_super_segura":
            print("⚠️ AVISO: Usando SECRET_KEY padrão! Configure no seu .env")


settings = Settings()
settings.validate()
