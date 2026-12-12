from tests.conftest import auth_headers, login, register


def test_register_creates_user(client):
    response = register(client, email="Alice@Example.com")
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice@example.com"  # stored in lowercase
    assert body["is_active"] is True
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email_is_rejected(client):
    register(client)
    response = register(client, email="ALICE@example.com")
    assert response.status_code == 409


def test_register_rejects_short_password(client):
    response = register(client, password="short")
    assert response.status_code == 422


def test_register_rejects_bad_email(client):
    response = register(client, email="not-an-email")
    assert response.status_code == 422


def test_login_returns_token(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password(client):
    register(client)
    response = login(client, password="wrong-password")
    assert response.status_code == 401


def test_login_unknown_email(client):
    response = login(client, email="nobody@example.com")
    assert response.status_code == 401


def test_me_requires_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_rejects_bad_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


def test_me_returns_current_user(client):
    headers = auth_headers(client)
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"
