"""Each user must only ever see their own data."""
from tests.conftest import auth_headers, create_job, create_profile


def test_users_only_see_their_own_profile(client):
    alice = auth_headers(client, email="alice@example.com")
    bob = auth_headers(client, email="bob@example.com")
    create_profile(client, alice, full_name="Alice")
    create_profile(client, bob, full_name="Bob")

    assert client.get("/profiles/me", headers=alice).json()["full_name"] == "Alice"
    assert client.get("/profiles/me", headers=bob).json()["full_name"] == "Bob"


def test_updating_profile_does_not_touch_other_user(client):
    alice = auth_headers(client, email="alice@example.com")
    bob = auth_headers(client, email="bob@example.com")
    create_profile(client, alice, full_name="Alice")
    create_profile(client, bob, full_name="Bob")

    client.patch("/profiles/me", json={"location": "Paris"}, headers=alice)

    assert client.get("/profiles/me", headers=bob).json()["location"] is None


def test_users_only_list_their_own_jobs(client):
    alice = auth_headers(client, email="alice@example.com")
    bob = auth_headers(client, email="bob@example.com")
    create_profile(client, alice)
    create_profile(client, bob)
    create_job(client, alice, title="Alice's job")
    create_job(client, bob, title="Bob's job")

    alice_titles = [j["title"] for j in client.get("/jobs/", headers=alice).json()]
    bob_titles = [j["title"] for j in client.get("/jobs/", headers=bob).json()]
    assert alice_titles == ["Alice's job"]
    assert bob_titles == ["Bob's job"]


def test_user_cannot_open_another_users_job(client):
    alice = auth_headers(client, email="alice@example.com")
    bob = auth_headers(client, email="bob@example.com")
    create_profile(client, alice)
    create_profile(client, bob)
    alice_job = create_job(client, alice).json()

    # Bob guesses Alice's job id: he should get "not found", not her data.
    response = client.get(f"/jobs/{alice_job['id']}", headers=bob)
    assert response.status_code == 404
