import logging
from typing import Any, Literal, Optional

from fastapi import APIRouter, Request, status
from pydantic import BaseModel, Field

router = APIRouter(prefix="/logs", tags=["Observability"])

LogLevelName = Literal["DEBUG", "INFO", "WARNING", "WARN", "ERROR", "CRITICAL"]

_LEVEL_MAP: dict[str, int] = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "WARN": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


class FrontendLogEntry(BaseModel):
    level: LogLevelName = "INFO"
    message: str = Field(..., min_length=1, max_length=4000)
    context: Optional[dict[str, Any]] = None
    url: Optional[str] = Field(default=None, max_length=512)
    client_timestamp: Optional[str] = Field(default=None, max_length=64)


@router.post("/frontend", status_code=status.HTTP_202_ACCEPTED)
def ingest_frontend_log(entry: FrontendLogEntry, request: Request) -> dict[str, str]:
    """Receive structured frontend log events and write them to logs/frontend.log."""
    fe_logger = logging.getLogger("autum.frontend")
    numeric_level = _LEVEL_MAP[entry.level]
    extra: dict[str, Any] = {
        "source": "frontend",
        "url": entry.url,
        "client_timestamp": entry.client_timestamp,
        "client_ip": request.client.host if request.client else None,
        "user_agent": request.headers.get("user-agent"),
    }
    if entry.context:
        extra["context"] = entry.context

    fe_logger.log(numeric_level, entry.message, extra=extra)
    return {"status": "accepted"}
