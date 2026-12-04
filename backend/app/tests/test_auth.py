def test_user_registration_and_login(client):
    # 1. Register
    reg_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123",
    }
    response = client.post("/auth/register", json=reg_data)
    assert response.status_code == 200

    # 2. Login
    login_data = {
        "username": "testuser",
        "password": "testpassword123",
    }
    response = client.post("/auth/login", data=login_data)
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # 3. Get Me
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"


def test_api_key_lifecycle(client):
    # Login first
    login_data = {"username": "testuser", "password": "testpassword123"}
    response = client.post("/auth/login", data=login_data)
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create API Key
    response = client.post(
        "/auth/api-keys", json={"name": "Test Key"}, headers=headers
    )
    assert response.status_code == 200
    key_data = response.json()
    assert "raw_key" in key_data
    assert key_data["raw_key"].startswith("ak_live_")
    raw_key = key_data["raw_key"]
    key_id = key_data["id"]

    # 2. List API Keys
    response = client.get("/auth/api-keys", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1

    # 3. Use API Key to access External API
    api_headers = {"X-API-Key": raw_key}
    response = client.get("/api/v1/ping", headers=api_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["authenticated_as"] == "testuser"

    response = client.get("/api/v1/me", headers=api_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

    # 4. Revoke API Key
    response = client.delete(f"/auth/api-keys/{key_id}", headers=headers)
    assert response.status_code == 200

    # 5. Verify API Key is revoked
    response = client.get("/api/v1/me", headers=api_headers)
    assert response.status_code == 401
