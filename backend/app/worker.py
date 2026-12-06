"""Optional asynchronous worker queue using arq + Redis, with BackgroundTasks fallback."""

import logging
from typing import Any, Callable

from fastapi import BackgroundTasks

from app.core.config import settings
from app.services.email_service import EmailService

logger = logging.getLogger("autum.worker")


async def send_welcome_email_job(ctx: dict[str, Any], email: str, username: str, language: str = "en") -> None:
    EmailService.send_welcome_email(to_email=email, username=username, language=language)


async def send_verification_email_job(
    ctx: dict[str, Any], email: str, username: str, verify_link: str, language: str = "en"
) -> None:
    EmailService.send_verification_email(
        to_email=email, username=username, verify_link=verify_link, language=language
    )


async def enqueue_or_background(
    background_tasks: BackgroundTasks,
    job_name: str,
    fallback_fn: Callable[..., Any],
    *args: Any,
    **kwargs: Any,
) -> str:
    """Enqueue job to Redis/arq when REDIS_URL is configured; otherwise run via BackgroundTasks."""
    if settings.REDIS_URL:
        try:
            from arq import create_pool
            from arq.connections import RedisSettings

            pool = await create_pool(RedisSettings.from_dsn(settings.REDIS_URL))
            try:
                await pool.enqueue_job(job_name, *args, **kwargs)
                return "arq"
            finally:
                await pool.close()
        except Exception as exc:
            logger.warning("Failed to enqueue job '%s' to Redis (%s); falling back to BackgroundTasks.", job_name, exc)

    background_tasks.add_task(fallback_fn, *args, **kwargs)
    return "background_tasks"


def _get_redis_settings() -> Any:
    from arq.connections import RedisSettings

    dsn = settings.REDIS_URL or "redis://redis:6379/0"
    return RedisSettings.from_dsn(dsn)


class WorkerSettings:
    """arq worker configuration: `arq app.worker.WorkerSettings`."""

    functions = [send_welcome_email_job, send_verification_email_job]
    redis_settings = property(lambda self: _get_redis_settings())
