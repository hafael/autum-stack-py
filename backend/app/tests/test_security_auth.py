from app.core import security
from app.core.config import settings
from app.core.rate_limit import rate_limiter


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
