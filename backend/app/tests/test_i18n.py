def test_locales_endpoint(client):
    response = client.get("/locales")
    assert response.status_code == 200
    data = response.json()
    assert data["default"] == "en"
    codes = [item["code"] for item in data["locales"]]
    assert "en" in codes
    assert "pt-BR" in codes
    assert "es" in codes


def test_root_translation_by_accept_language(client):
    # Default (no header) -> English
    res_default = client.get("/")
    assert res_default.status_code == 200
    assert "Welcome to" in res_default.json()["message"]
    assert res_default.headers.get("Content-Language") == "en"

    # Portuguese
    res_pt = client.get("/", headers={"Accept-Language": "pt-BR,pt;q=0.9"})
    assert res_pt.status_code == 200
    assert "Bem-vindo" in res_pt.json()["message"]
    assert res_pt.headers.get("Content-Language") == "pt-BR"

    # Spanish
    res_es = client.get("/", headers={"Accept-Language": "es-ES,es;q=0.9"})
    assert res_es.status_code == 200
    assert "Bienvenido" in res_es.json()["message"]
    assert res_es.headers.get("Content-Language") == "es"


def test_auth_error_translations_and_user_language_preference(client):
    # Invalid login in English (default)
    res_en = client.post("/auth/login", data={"username": "noone", "password": "wrong"})
    assert res_en.status_code == 401
    assert res_en.json()["detail"] == "Incorrect username or password"

    # Invalid login in Portuguese
    res_pt = client.post(
        "/auth/login",
        data={"username": "noone", "password": "wrong"},
        headers={"Accept-Language": "pt-BR"},
    )
    assert res_pt.status_code == 401
    assert res_pt.json()["detail"] == "Usuário ou senha incorretos"

    # Invalid login in Spanish
    res_es = client.post(
        "/auth/login",
        data={"username": "noone", "password": "wrong"},
        headers={"Accept-Language": "es"},
    )
    assert res_es.status_code == 401
    assert res_es.json()["detail"] == "Usuario o contraseña incorrectos"

    # Register user with Spanish language
    reg_res = client.post(
        "/auth/register",
        json={
            "username": "i18nuser",
            "email": "i18n@example.com",
            "password": "testpassword123",
            "language": "es",
        },
    )
    assert reg_res.status_code == 200
    assert reg_res.json()["language"] == "es"

    # Login and update language to pt-BR
    login_res = client.post(
        "/auth/login", data={"username": "i18nuser", "password": "testpassword123"}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    update_res = client.put("/auth/me", json={"language": "pt-BR"}, headers=headers)
    assert update_res.status_code == 200
    assert update_res.json()["language"] == "pt-BR"

    # Reject unsupported language
    bad_lang_res = client.put("/auth/me", json={"language": "xx-YY"}, headers=headers)
    assert bad_lang_res.status_code == 422
