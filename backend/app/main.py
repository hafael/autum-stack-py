import os
from pathlib import Path

from autum import create_app

from . import models
from .core.config import settings
from .database import get_db

_uploads_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads"
)

app = create_app(
    settings=settings,
    user_model=models.User,
    api_key_model=models.APIKey,
    refresh_token_model=models.RefreshToken,
    audit_log_model=models.AuditLog,
    get_db=get_db,
    app_locales_dir=Path(__file__).resolve().parent / "locales",
    uploads_dir=_uploads_dir,
    mount_static=True,
    validate_settings=False,  # settings.validate() already ran on config import
)
