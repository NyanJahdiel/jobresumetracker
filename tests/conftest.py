"""Shared test setup.

The tests use a temporary in-memory SQLite database, so you do NOT need
MySQL running and your real data is never touched.
"""
import os

# These must be set BEFORE the app is imported, because app/database.py and
# app/security.py read them at import time. load_dotenv() does not overwrite
# values that are already set, so your real .env file is ignored here.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-only-for-tests-0123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # one shared connection so every request sees the same data
)
TestingSessionLocal = sessionmaker(
    bind=test_engine, autoflush=False, expire_on_commit=False
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    """A test client with a fresh, empty database for each test."""
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# ---- small helpers used by the tests ----

def register(client, email="alice@example.com", password="password123"):
    return client.post("/auth/register", json={"email": email, "password": password})


def login(client, email="alice@example.com", password="password123"):
    return client.post("/auth/login", data={"username": email, "password": password})


def auth_headers(client, email="alice@example.com", password="password123"):
    """Register + log in a user and return headers with their token."""
    register(client, email, password)
    token = login(client, email, password).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_profile(client, headers, full_name="Alice Test"):
    return client.post(
        "/profiles/me",
        json={"full_name": full_name, "email": "ignored@example.com", "skills": "Python"},
        headers=headers,
    )


def create_job(client, headers, title="Backend Developer", company="Acme"):
    return client.post(
        "/jobs/",
        json={"title": title, "company": company, "posting_text": "We need Python skills."},
        headers=headers,
    )
