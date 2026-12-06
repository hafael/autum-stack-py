import json
import logging
import sys
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi import BackgroundTasks
from PIL import Image

from autum.observability.logging import JsonLogFormatter, configure_logging, init_sentry, request_id_ctx
from autum.storage import (
    GCSStorageDriver,
    LocalStorageDriver,
    S3StorageDriver,
    StorageService,
    get_storage_service,
)
from app.worker import enqueue_or_background


def test_local_storage_driver_save_url_delete(tmp_path):
    driver = LocalStorageDriver(base_dir=str(tmp_path), base_url="/static")
    url = driver.save("avatars/test.png", b"png-bytes", content_type="image/png")

    assert url == "/static/avatars/test.png"
    assert driver.get_url("avatars/test.png") == "/static/avatars/test.png"
    assert (tmp_path / "avatars" / "test.png").read_bytes() == b"png-bytes"

    driver.delete("avatars/test.png")
    assert not (tmp_path / "avatars" / "test.png").exists()


def test_s3_storage_driver_with_mock_client():
    mock_client = MagicMock()
    driver = S3StorageDriver(
        bucket="my-bucket",
        region="us-east-1",
        client=mock_client,
    )

    url = driver.save("avatars/pic.jpg", b"jpg-bytes", content_type="image/jpeg")
    assert url == "https://my-bucket.s3.us-east-1.amazonaws.com/avatars/pic.jpg"
    mock_client.put_object.assert_called_once_with(
        Bucket="my-bucket",
        Key="avatars/pic.jpg",
        Body=b"jpg-bytes",
        ContentType="image/jpeg",
    )

    driver.delete("avatars/pic.jpg")
    mock_client.delete_object.assert_called_once_with(Bucket="my-bucket", Key="avatars/pic.jpg")


def test_gcs_storage_driver_with_mock_client():
    mock_blob = MagicMock()
    mock_bucket = MagicMock()
    mock_bucket.blob.return_value = mock_blob
    mock_client = MagicMock()
    mock_client.bucket.return_value = mock_bucket

    driver = GCSStorageDriver(bucket="gcs-bucket", client=mock_client)
    url = driver.save("avatars/gcs.png", b"data", content_type="image/png")

    assert url == "https://storage.googleapis.com/gcs-bucket/avatars/gcs.png"
    mock_bucket.blob.assert_called_with("avatars/gcs.png")
    mock_blob.upload_from_string.assert_called_once_with(b"data", content_type="image/png")

    driver.delete("avatars/gcs.png")
    mock_blob.delete.assert_called_once()


def test_get_storage_service_factory():
    local_svc = get_storage_service("local")
    assert isinstance(local_svc, StorageService)
    assert isinstance(local_svc.driver, LocalStorageDriver)

    try:
        get_storage_service("unknown-driver")
        assert False, "Expected ValueError for unsupported driver"
    except ValueError as exc:
        assert "Unsupported storage driver" in str(exc)


def test_upload_avatar_uses_storage_service_mock_cloud(client, db, monkeypatch):
    from autum.security import password as security
    from app.models import User

    user = User(
        username="cloud_avatar_u",
        email="cloud_avatar_u@example.com",
        password_hash=security.get_password_hash("StrongPass123!"),
        role="user",
        is_verified=True,
    )
    db.add(user)
    db.commit()

    login_res = client.post(
        "/auth/login",
        data={"username": "cloud_avatar_u", "password": "StrongPass123!"},
    )
    token = login_res.json()["access_token"]

    mock_client = MagicMock()
    cloud_service = StorageService(
        S3StorageDriver(
            bucket="prod-assets",
            region="us-central1",
            public_url="https://cdn.example.com",
            client=mock_client,
        )
    )
    monkeypatch.setattr("autum.auth.router.get_storage_service", lambda **_: cloud_service)

    img_buf = BytesIO()
    Image.new("RGB", (32, 32), color="green").save(img_buf, format="PNG")
    res = client.post(
        "/auth/upload-avatar",
        files={"file": ("avatar.png", img_buf.getvalue(), "image/png")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["url"].startswith("https://cdn.example.com/avatars/")
    assert mock_client.put_object.called


def test_request_id_header_and_structured_json_logging(client, caplog):
    formatter = JsonLogFormatter()
    token = request_id_ctx.set("req-12345")
    try:
        record = logging.LogRecord(
            name="autum",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="HTTP request completed",
            args=(),
            exc_info=None,
        )
        record.request_id = "req-12345"
        record.method = "GET"
        record.path = "/health"
        record.status_code = 200
        record.latency_ms = 1.23
        parsed = json.loads(formatter.format(record))
        assert parsed["request_id"] == "req-12345"
        assert parsed["method"] == "GET"
        assert parsed["path"] == "/health"
        assert parsed["status_code"] == 200
        assert parsed["latency_ms"] == 1.23
    finally:
        request_id_ctx.reset(token)

    with caplog.at_level(logging.INFO, logger="autum"):
        res = client.get("/health", headers={"X-Request-ID": "trace-abc-999"})
    assert res.status_code == 200
    assert res.headers.get("X-Request-ID") == "trace-abc-999"

    res_auto = client.get("/health")
    assert res_auto.status_code == 200
    assert res_auto.headers.get("X-Request-ID")


def test_init_sentry_optional(monkeypatch):
    assert init_sentry("", "development") is False

    fake_sentry = SimpleNamespace(init=MagicMock())
    monkeypatch.setitem(sys.modules, "sentry_sdk", fake_sentry)
    assert init_sentry("https://example@sentry.io/123", "production", 0.25) is True
    fake_sentry.init.assert_called_once_with(
        dsn="https://example@sentry.io/123",
        environment="production",
        traces_sample_rate=0.25,
    )
    configure_logging(level="INFO", log_format="json")


def test_enqueue_or_background_falls_back_to_background_tasks(monkeypatch):
    import asyncio

    monkeypatch.setattr("app.worker.settings.REDIS_URL", "")
    bg = BackgroundTasks()
    called = []

    def sample_task(value: str) -> None:
        called.append(value)

    backend_used = asyncio.run(enqueue_or_background(bg, "sample_job", sample_task, "ok"))
    assert backend_used == "background_tasks"
    assert len(bg.tasks) == 1
