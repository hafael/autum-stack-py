import autum.security as security
from autum.security.rate_limit import account_lockout, rate_limiter

from app.core.config import settings


def test_password_policy_rejects_short_passwords(client):
    res_en = client.post(
        "/auth/register",
        json={
            "username": "shortpass",
            "email": "short@example.com",
            "password": "123",
        },
    )
    assert res_en.status_code == 422
    assert "at least 8 characters" in str(res_en.json())

    res_pt = client.post(
        "/auth/register",
        json={
            "username": "shortpass",
            "email": "short@example.com",
            "password": "123",
        },
        headers={"Accept-Language": "pt-BR"},
    )
    assert res_pt.status_code == 422
    assert "no mínimo 8 caracteres" in str(res_pt.json())


def test_security_headers_present(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert res.headers.get("Permissions-Policy") == "geolocation=(), microphone=(), camera=()"
    assert res.headers.get("X-Permitted-Cross-Domain-Policies") == "none"
    assert "default-src 'self'" in (res.headers.get("Content-Security-Policy") or "")


def test_email_verification_and_refresh_token_rotation(client, monkeypatch):
    monkeypatch.setattr(settings, "REQUIRE_EMAIL_VERIFICATION", True)

    reg = client.post(
        "/auth/register",
        json={
            "username": "verifyuser",
            "email": "verify@example.com",
            "password": "strongpassword123",
        },
    )
    assert reg.status_code == 200
    assert reg.json()["is_verified"] is False

    # Login blocked before verification
    blocked = client.post(
        "/auth/login",
        data={"username": "verifyuser", "password": "strongpassword123"},
    )
    assert blocked.status_code == 403

    # Verify email using token
    verify_token = security.create_email_verification_token("verify@example.com")
    verify_res = client.get(f"/auth/verify-email?token={verify_token}")
    assert verify_res.status_code == 200

    # Login now succeeds and issues refresh_token
    login_res = client.post(
        "/auth/login",
        data={"username": "verifyuser", "password": "strongpassword123"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    assert "access_token" in tokens
    assert tokens["refresh_token"].startswith("rt_")

    old_refresh = tokens["refresh_token"]

    # Refresh rotates token
    ref_res = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert ref_res.status_code == 200
    new_tokens = ref_res.json()
    assert new_tokens["refresh_token"] != old_refresh

    # Old refresh token cannot be reused
    reuse_res = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert reuse_res.status_code == 401

    # Logout revokes current refresh token
    logout_res = client.post(
        "/auth/logout", json={"refresh_token": new_tokens["refresh_token"]}
    )
    assert logout_res.status_code == 200

    after_logout = client.post(
        "/auth/refresh", json={"refresh_token": new_tokens["refresh_token"]}
    )
    assert after_logout.status_code == 401


def test_auth_rate_limiting(client, monkeypatch):
    rate_limiter.reset()
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(settings, "RATE_LIMIT_AUTH_MAX_REQUESTS", 2)
    monkeypatch.setattr(settings, "RATE_LIMIT_AUTH_WINDOW_SECONDS", 60)

    for _ in range(2):
        res = client.post(
            "/auth/login", data={"username": "nobody", "password": "wrongpassword"}
        )
        assert res.status_code == 401

    limited = client.post(
        "/auth/login", data={"username": "nobody", "password": "wrongpassword"}
    )
    assert limited.status_code == 429
    assert "Retry-After" in limited.headers
    rate_limiter.reset()


def test_password_reset_token_purpose_and_single_use(client, db):
    from app import models

    rate_limiter.reset()
    account_lockout.reset()

    client.post(
        "/auth/register",
        json={
            "username": "resetuser",
            "email": "resetuser@example.com",
            "password": "initialpassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "resetuser", "password": "initialpassword123"},
    )
    assert login_res.status_code == 200
    old_access = login_res.json()["access_token"]
    old_refresh = login_res.json()["refresh_token"]

    # Regular access token must not work for password reset
    wrong_purpose = client.post(
        "/auth/reset-password",
        json={"token": old_access, "new_password": "newpassword123"},
    )
    assert wrong_purpose.status_code == 400

    user = db.query(models.User).filter(models.User.username == "resetuser").first()
    reset_token = security.create_password_reset_token(
        email=user.email,
        password_hash=user.password_hash,
    )

    reset_res = client.post(
        "/auth/reset-password",
        json={"token": reset_token, "new_password": "newpassword123"},
    )
    assert reset_res.status_code == 200

    # Reset token cannot be reused
    reuse_reset = client.post(
        "/auth/reset-password",
        json={"token": reset_token, "new_password": "anotherpassword123"},
    )
    assert reuse_reset.status_code == 400

    # Old access token and refresh token were revoked via token_version + refresh revocation
    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {old_access}"})
    assert me_res.status_code == 401
    ref_res = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert ref_res.status_code == 401


def test_refresh_token_reuse_revokes_all_sessions(client):
    rate_limiter.reset()
    account_lockout.reset()

    client.post(
        "/auth/register",
        json={
            "username": "reuseuser",
            "email": "reuseuser@example.com",
            "password": "strongpassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "reuseuser", "password": "strongpassword123"},
    )
    assert login_res.status_code == 200
    token_1 = login_res.json()["refresh_token"]

    # Rotate once -> token_2 is now active
    rot_res = client.post("/auth/refresh", json={"refresh_token": token_1})
    assert rot_res.status_code == 200
    token_2 = rot_res.json()["refresh_token"]
    access_2 = rot_res.json()["access_token"]

    # Replay revoked token_1 -> triggers global revocation of token_2 and access_2
    replay_res = client.post("/auth/refresh", json={"refresh_token": token_1})
    assert replay_res.status_code == 401

    after_replay_refresh = client.post("/auth/refresh", json={"refresh_token": token_2})
    assert after_replay_refresh.status_code == 401

    after_replay_me = client.get("/auth/me", headers={"Authorization": f"Bearer {access_2}"})
    assert after_replay_me.status_code == 401


def test_cookie_refresh_and_csrf_protection(client):
    rate_limiter.reset()
    account_lockout.reset()

    client.post(
        "/auth/register",
        json={
            "username": "cookieuser",
            "email": "cookieuser@example.com",
            "password": "strongpassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "cookieuser", "password": "strongpassword123"},
    )
    assert login_res.status_code == 200
    assert settings.REFRESH_COOKIE_NAME in login_res.cookies
    assert settings.CSRF_COOKIE_NAME in login_res.cookies
    csrf_token = login_res.cookies[settings.CSRF_COOKIE_NAME]

    # Cookie refresh without X-CSRF-Token header fails with 403
    no_csrf = client.post("/auth/refresh")
    assert no_csrf.status_code == 403

    # Cookie refresh with matching X-CSRF-Token succeeds
    with_csrf = client.post(
        "/auth/refresh",
        headers={settings.CSRF_HEADER_NAME: csrf_token},
    )
    assert with_csrf.status_code == 200
    new_csrf = with_csrf.cookies[settings.CSRF_COOKIE_NAME]

    # Cookie logout without CSRF fails with 403, with CSRF succeeds
    logout_no_csrf = client.post("/auth/logout")
    assert logout_no_csrf.status_code == 403

    logout_ok = client.post(
        "/auth/logout",
        headers={settings.CSRF_HEADER_NAME: new_csrf},
    )
    assert logout_ok.status_code == 200


def test_account_lockout_after_failed_attempts(client, monkeypatch):
    rate_limiter.reset()
    account_lockout.reset()
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)
    monkeypatch.setattr(settings, "ACCOUNT_LOCKOUT_ENABLED", True)
    monkeypatch.setattr(settings, "ACCOUNT_LOCKOUT_MAX_ATTEMPTS", 3)
    monkeypatch.setattr(settings, "ACCOUNT_LOCKOUT_DURATION_SECONDS", 60)

    for _ in range(3):
        res = client.post(
            "/auth/login",
            data={"username": "lockeduser", "password": "wrongpassword"},
        )
        assert res.status_code == 401

    locked = client.post(
        "/auth/login",
        data={"username": "lockeduser", "password": "wrongpassword"},
    )
    assert locked.status_code == 429
    assert "Retry-After" in locked.headers
    account_lockout.reset()


def test_trusted_proxy_ip_resolution_blocks_spoofing():
    from types import SimpleNamespace
    from autum.security.rate_limit import get_client_ip

    untrusted_req = SimpleNamespace(
        client=SimpleNamespace(host="203.0.113.5"),
        headers={"X-Forwarded-For": "1.2.3.4"},
    )
    assert get_client_ip(untrusted_req) == "203.0.113.5"

    trusted_req = SimpleNamespace(
        client=SimpleNamespace(host="172.18.0.5"),
        headers={"X-Forwarded-For": "198.51.100.10, 172.18.0.5"},
    )
    assert get_client_ip(trusted_req) == "198.51.100.10"


def test_hybrid_rate_limiter_redis_and_fallback(monkeypatch):
    from autum.security.rate_limit import HybridRateLimiter
    from fastapi import HTTPException
    import pytest

    limiter = HybridRateLimiter()
    monkeypatch.setattr(settings, "REDIS_URL", "redis://127.0.0.1:63999/0")

    # Falls back to in-memory when Redis is unreachable and still enforces limit
    limiter.check("test:fallback", max_requests=1, window_seconds=60)
    with pytest.raises(HTTPException) as exc:
        limiter.check("test:fallback", max_requests=1, window_seconds=60)
    assert exc.value.status_code == 429

    # Uses Redis pipeline when available
    class FakePipe:
        def __init__(self):
            self.count = 0

        def zremrangebyscore(self, *a):
            return self

        def zcard(self, *a):
            return self

        def zadd(self, *a):
            return self

        def expire(self, *a):
            return self

        def execute(self):
            return (0, 1, 1, True)

    class FakeRedis:
        def pipeline(self):
            return FakePipe()

        def zrem(self, *a):
            return 1

    monkeypatch.setattr(limiter, "_get_redis", lambda: FakeRedis())
    with pytest.raises(HTTPException) as exc2:
        limiter.check("test:redis", max_requests=1, window_seconds=60)
    assert exc2.value.status_code == 429


def test_frontend_logs_rate_limiting(client, monkeypatch):
    rate_limiter.reset()
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(settings, "RATE_LIMIT_LOGS_MAX_REQUESTS", 2)
    monkeypatch.setattr(settings, "RATE_LIMIT_LOGS_WINDOW_SECONDS", 60)

    for _ in range(2):
        res = client.post("/logs/frontend", json={"level": "INFO", "message": "hello"})
        assert res.status_code == 202

    limited = client.post("/logs/frontend", json={"level": "INFO", "message": "flood"})
    assert limited.status_code == 429
    rate_limiter.reset()


def test_api_key_expiration_and_limit(client, db, monkeypatch):
    from datetime import datetime, timedelta
    from app import models

    rate_limiter.reset()
    account_lockout.reset()
    monkeypatch.setattr(settings, "MAX_API_KEYS_PER_USER", 2)

    client.post(
        "/auth/register",
        json={
            "username": "apikeylimit",
            "email": "apikeylimit@example.com",
            "password": "strongpassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "apikeylimit", "password": "strongpassword123"},
    )
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    k1 = client.post(
        "/auth/api-keys",
        json={"name": "k1", "expires_in_days": 30, "scopes": ["read"]},
        headers=headers,
    )
    assert k1.status_code == 200
    assert k1.json()["scopes"] == "read"
    assert k1.json()["expires_at"] is not None

    k2 = client.post("/auth/api-keys", json={"name": "k2"}, headers=headers)
    assert k2.status_code == 200

    # 3rd key exceeds limit
    k3 = client.post("/auth/api-keys", json={"name": "k3"}, headers=headers)
    assert k3.status_code == 400

    # Force expiration on k1 and verify 401
    db_k1 = db.query(models.APIKey).filter(models.APIKey.id == k1.json()["id"]).first()
    db_k1.expires_at = datetime.utcnow() - timedelta(minutes=1)
    db.commit()

    ping_expired = client.get("/api/v1/ping", headers={"X-API-Key": k1.json()["raw_key"]})
    assert ping_expired.status_code == 401


def test_user_disable_revokes_access_and_api_keys(client, db):
    from app import models

    rate_limiter.reset()
    account_lockout.reset()

    client.post(
        "/auth/register",
        json={
            "username": "disableme",
            "email": "disableme@example.com",
            "password": "strongpassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "disableme", "password": "strongpassword123"},
    )
    token = login_res.json()["access_token"]
    refresh = login_res.json()["refresh_token"]
    headers = {"Authorization": f"Bearer {token}"}

    key_res = client.post("/auth/api-keys", json={"name": "active"}, headers=headers)
    raw_key = key_res.json()["raw_key"]

    user = db.query(models.User).filter(models.User.username == "disableme").first()
    user.is_active = False
    db.commit()

    assert client.get("/auth/me", headers=headers).status_code == 403
    assert (
        client.post(
            "/auth/login",
            data={"username": "disableme", "password": "strongpassword123"},
        ).status_code
        == 403
    )
    assert (
        client.post("/auth/refresh", json={"refresh_token": refresh}).status_code == 403
    )
    assert client.get("/api/v1/ping", headers={"X-API-Key": raw_key}).status_code == 403


def test_health_sanitizes_db_error(client):
    from autum.database import get_db
    from app.main import app

    class BrokenDB:
        def execute(self, *args, **kwargs):
            raise RuntimeError("postgresql://secret:pass@db:5432/prod")

    original_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = lambda: BrokenDB()
    try:
        res = client.get("/health")
        assert res.status_code == 503
        assert res.json() == {"status": "error", "db": "unavailable"}
        assert "secret:pass" not in res.text
    finally:
        if original_override is not None:
            app.dependency_overrides[get_db] = original_override
        else:
            app.dependency_overrides.pop(get_db, None)


def test_password_policy_complexity_max_and_common(client):
    rate_limiter.reset()

    # Letters only (no digit)
    res_no_digit = client.post(
        "/auth/register",
        json={"username": "pwduser1", "email": "p1@example.com", "password": "onlyletters"},
    )
    assert res_no_digit.status_code == 422

    # Common weak password
    res_common = client.post(
        "/auth/register",
        json={"username": "pwduser2", "email": "p2@example.com", "password": "qwerty123"},
    )
    assert res_common.status_code == 422

    # Over 128 chars
    res_long = client.post(
        "/auth/register",
        json={"username": "pwduser3", "email": "p3@example.com", "password": "a1" * 65},
    )
    assert res_long.status_code == 422


def test_upload_image_strips_exif_metadata():
    import asyncio
    from io import BytesIO
    from PIL import Image
    from starlette.datastructures import UploadFile
    from autum.security.uploads import validate_image_file

    buf = BytesIO()
    img = Image.new("RGB", (64, 64), color="blue")
    exif = Image.Exif()
    exif[0x010E] = "Sensitive Camera Info"
    img.save(buf, format="JPEG", exif=exif.tobytes())
    buf.seek(0)

    upload = UploadFile(filename="photo.jpg", file=buf)
    cleaned_bytes = asyncio.run(validate_image_file(upload, max_size_mb=5))

    with Image.open(BytesIO(cleaned_bytes)) as clean_img:
        assert len(clean_img.getexif()) == 0


def test_admin_pagination_limits(client, db):
    from app import models

    rate_limiter.reset()
    client.post(
        "/auth/register",
        json={
            "username": "superpag",
            "email": "superpag@example.com",
            "password": "strongpassword123",
        },
    )
    user = db.query(models.User).filter(models.User.username == "superpag").first()
    user.role = "superadmin"
    db.commit()

    login_res = client.post(
        "/auth/login",
        data={"username": "superpag", "password": "strongpassword123"},
    )
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    bad_size = client.get("/admin/users?size=500", headers=headers)
    assert bad_size.status_code == 422

    ok_size = client.get("/admin/users?size=10", headers=headers)
    assert ok_size.status_code == 200
    assert "password_hash" not in str(ok_size.json())


def test_json_log_formatter_redacts_secrets():
    import json
    import logging
    from autum.observability.logging import JsonLogFormatter

    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        name="autum.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="test log",
        args=(),
        exc_info=None,
    )
    record.context = {
        "password": "my-secret-password",
        "token": "rt_secret",
        "nested": {"authorization": "Bearer xyz", "user": "alice"},
    }
    output = json.loads(formatter.format(record))
    assert output["context"]["password"] == "[REDACTED]"
    assert output["context"]["token"] == "[REDACTED]"
    assert output["context"]["nested"]["authorization"] == "[REDACTED]"
    assert output["context"]["nested"]["user"] == "alice"


def test_audit_logs_recorded_and_queryable(client, db):
    from app import models

    rate_limiter.reset()
    account_lockout.reset()

    client.post(
        "/auth/register",
        json={
            "username": "auditadmin",
            "email": "auditadmin@example.com",
            "password": "strongpassword123",
        },
    )
    # Failed login generates login_failed
    client.post(
        "/auth/login",
        data={"username": "auditadmin", "password": "wrongpassword1"},
    )

    # Regular login
    login_res = client.post(
        "/auth/login",
        data={"username": "auditadmin", "password": "strongpassword123"},
    )
    assert login_res.status_code == 200
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # Regular user cannot read /admin/audit-logs
    assert client.get("/admin/audit-logs", headers=headers).status_code == 403

    # Create & revoke API key
    key_res = client.post("/auth/api-keys", json={"name": "audit-key"}, headers=headers)
    assert key_res.status_code == 200
    client.delete(f"/auth/api-keys/{key_res.json()['id']}", headers=headers)

    # Promote to superadmin and query audit logs
    user = db.query(models.User).filter(models.User.username == "auditadmin").first()
    user.role = "superadmin"
    db.commit()

    logs_res = client.get("/admin/audit-logs?size=50", headers=headers)
    assert logs_res.status_code == 200
    event_types = {item["event_type"] for item in logs_res.json()["items"]}
    assert {"login_failed", "login_success", "api_key_created", "api_key_revoked"}.issubset(
        event_types
    )
