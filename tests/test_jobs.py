from tests.conftest import auth_headers, create_job, create_profile


def test_jobs_require_login(client):
    assert client.get("/jobs/").status_code == 401


def test_cannot_add_job_without_profile(client):
    headers = auth_headers(client)
    assert create_job(client, headers).status_code == 404


def test_create_list_and_get_job(client):
    headers = auth_headers(client)
    create_profile(client, headers)

    response = create_job(client, headers)
    assert response.status_code == 201
    job = response.json()
    assert job["title"] == "Backend Developer"
    assert job["company"] == "Acme"

    response = client.get("/jobs/", headers=headers)
    assert response.status_code == 200
    assert [j["id"] for j in response.json()] == [job["id"]]

    response = client.get(f"/jobs/{job['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Backend Developer"


def test_jobs_listed_newest_first(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    first = create_job(client, headers, title="First").json()
    second = create_job(client, headers, title="Second").json()
    ids = [j["id"] for j in client.get("/jobs/", headers=headers).json()]
    assert ids == [second["id"], first["id"]]


def test_get_missing_job_returns_404(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    assert client.get("/jobs/9999", headers=headers).status_code == 404


def test_create_job_rejects_empty_title(client):
    headers = auth_headers(client)
    create_profile(client, headers)
    response = client.post(
        "/jobs/", json={"title": "", "company": "Acme", "posting_text": "x"}, headers=headers
    )
    assert response.status_code == 422
