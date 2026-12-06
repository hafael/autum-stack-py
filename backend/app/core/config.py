from pathlib import Path

from autum.config import DEFAULT_SECRET_KEY, AutumSettings, configure_settings


def _default_log_dir() -> str:
    backend_root = Path(__file__).resolve().parents[2]
    if backend_root.name == "backend":
        return str(backend_root.parent / "logs")
    return str(backend_root / "logs")


class Settings(AutumSettings):
    """Application settings inheriting from AutumSettings."""

    LOG_DIR: str = _default_log_dir()

    def validate(self) -> None:
        self.validate_security()


settings = Settings()
configure_settings(settings)
settings.validate()
