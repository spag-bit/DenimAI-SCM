from fastapi.testclient import TestClient
from sqlmodel import Session

from app.core.config import settings
from app.modules.users.service import get_user_by_email
from tests.utils.utils import random_email, random_lower_string


def test_register_with_valid_email_returns_200(client: TestClient) -> None:
    email = random_email()
    password = random_lower_string() + "A1"  # meets strength requirements
    data = {"email": email, "password": password, "full_name": "Test User"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 200
    created_user = r.json()
    assert created_user["email"] == email


def test_register_with_duplicate_email_returns_400(
    client: TestClient, db: Session
) -> None:
    email = random_email()
    password = random_lower_string() + "A1"
    # First registration
    data = {"email": email, "password": password, "full_name": "Test User"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 200
    # Second registration with same email
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 400
    # Should NOT reveal that email already exists
    assert r.json()["detail"] == "Registration failed"


def test_register_with_invalid_email_returns_422(client: TestClient) -> None:
    data = {"email": "not-an-email", "password": "ValidPass1", "full_name": "Test"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 422


def test_register_with_weak_password_returns_422(client: TestClient) -> None:
    email = random_email()
    data = {"email": email, "password": "short", "full_name": "Test"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 422


def test_register_creates_user_in_db(client: TestClient, db: Session) -> None:
    email = random_email()
    password = random_lower_string() + "A1"
    data = {"email": email, "password": password, "full_name": "DB Test User"}
    r = client.post(f"{settings.API_V1_STR}/users/signup", json=data)
    assert r.status_code == 200
    user = get_user_by_email(session=db, email=email)
    assert user is not None
    assert user.email == email
    # Password should be hashed, not plain text
    assert user.hashed_password != password
