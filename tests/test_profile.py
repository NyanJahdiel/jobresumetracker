from tests.conftest import auth_headers, create_profile


def test_profile_requires_login(client):
    assert client.get("/profiles/me").status_code == 401


def test_get_profile_before_creating_returns_404(client):
    headers = auth_headers(client)
    assert client.get("/profiles/me", headers=headers).status_code == 404


def test_create_and_get_profile(client):
    headers = auth_headers(client)
    response = create_profile(client, headers)
    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Alice Test"
    # The email always comes from the logged-in account, not the request body.
    assert body["email"] == "alice@example.com"

    response = client.get("/profiles/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["skills"] == "Python"


def test_cannot_create_two_profiles(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    assert create_profile(client, headers).status_code == 409


def test_update_profile(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    response = client.patch(
        "/profiles/me", json={"location": "Nairobi", "skills": "Python, SQL"}, headers=headers
    )
    assert response.status_code == 200
    body = response.json()
    assert body["location"] == "Nairobi"
    assert body["skills"] == "Python, SQL"
    assert body["full_name"] == "Alice Test"  # unchanged fields stay the same


def test_update_profile_cannot_clear_full_name(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    response = client.patch("/profiles/me", json={"full_name": None}, headers=headers)
    assert response.status_code == 422
