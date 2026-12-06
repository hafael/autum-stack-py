from io import BytesIO
from PIL import Image

import autum.security as security

from app import models


def _create_user_and_token(client, db, username: str, email: str, role: str = "user") -> tuple[int, str]:
    user = models.User(
        username=username,
        email=email,
        password_hash=security.get_password_hash("password123"),
        role=role,
        is_verified=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    login = client.post("/auth/login", data={"username": username, "password": "password123"})
    assert login.status_code == 200
    return user.id, login.json()["access_token"]  # type: ignore[return-value]


def test_admin_endpoints_and_permissions(client, db):
    regular_id, regular_token = _create_user_and_token(
        client, db, "regular_u", "regular_u@example.com", role="user"
    )
    _, super_token = _create_user_and_token(
        client, db, "super_u", "super_u@example.com", role="superadmin"
    )

    # Regular user is forbidden
    forbidden = client.get(
        "/admin/users/metrics", headers={"Authorization": f"Bearer {regular_token}"}
    )
    assert forbidden.status_code == 403

    super_headers = {"Authorization": f"Bearer {super_token}"}

    # Metrics
    metrics = client.get("/admin/users/metrics", headers=super_headers)
    assert metrics.status_code == 200
    assert metrics.json()["total_users"] >= 2

    # List users
    users_list = client.get("/admin/users?search=regular_u", headers=super_headers)
    assert users_list.status_code == 200
    assert users_list.json()["total"] >= 1

    # Detail
    detail = client.get(f"/admin/users/{regular_id}", headers=super_headers)
    assert detail.status_code == 200
    assert detail.json()["username"] == "regular_u"

    # Update role
    role_res = client.post(
        f"/admin/users/{regular_id}/role",
        json={"role": "admin"},
        headers=super_headers,
    )
    assert role_res.status_code == 200
    assert role_res.json()["role"] == "admin"

    # Invalid role
    bad_role = client.post(
        f"/admin/users/{regular_id}/role",
        json={"role": "owner"},
        headers=super_headers,
    )
    assert bad_role.status_code == 400


def test_forgot_and_reset_password_flow(client, db):
    _create_user_and_token(client, db, "reset_u", "reset_u@example.com")

    forgot = client.post("/auth/forgot-password", json={"email": "reset_u@example.com"})
    assert forgot.status_code == 200

    # Invalid token rejected
    bad_reset = client.post(
        "/auth/reset-password",
        json={"token": "invalid-token", "new_password": "newpassword123"},
    )
    assert bad_reset.status_code == 400

    # Valid token resets password
    user = db.query(models.User).filter(models.User.username == "reset_u").first()
    valid_token = security.create_password_reset_token(
        email=user.email, password_hash=user.password_hash
    )
    ok_reset = client.post(
        "/auth/reset-password",
        json={"token": valid_token, "new_password": "newpassword123"},
    )
    assert ok_reset.status_code == 200

    # Can log in with new password
    login = client.post(
        "/auth/login", data={"username": "reset_u", "password": "newpassword123"}
    )
    assert login.status_code == 200


def test_upload_avatar_validation_and_success(client, db, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _, token = _create_user_and_token(client, db, "avatar_u", "avatar_u@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    # Reject non-image file
    bad_res = client.post(
        "/auth/upload-avatar",
        files={"file": ("test.txt", b"not an image", "text/plain")},
        headers=headers,
    )
    assert bad_res.status_code == 400

    # Valid PNG upload
    img_buf = BytesIO()
    Image.new("RGB", (64, 64), color="blue").save(img_buf, format="PNG")
    img_buf.seek(0)

    ok_res = client.post(
        "/auth/upload-avatar",
        files={"file": ("avatar.png", img_buf.getvalue(), "image/png")},
        headers=headers,
    )
    assert ok_res.status_code == 200
    assert ok_res.json()["url"].startswith("/static/avatars/")
