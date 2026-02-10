import jwt
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.core.config import settings
from app.core.security import ALGORITHM
from tests.utils.utils import random_email, random_lower_string


def test_login_with_valid_credentials_returns_token(client: TestClient) -> None:
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    assert r.status_code == 200
    tokens = r.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"


def test_login_with_invalid_password_returns_400(client: TestClient) -> None:
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": "wrong_password_A1",
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    assert r.status_code == 400
    assert r.json()["detail"] == "Incorrect email or password"


def test_login_with_nonexistent_user_returns_400(client: TestClient) -> None:
    login_data = {
        "username": random_email(),
        "password": random_lower_string() + "A1",
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    assert r.status_code == 400


def test_login_jwt_contains_user_id(client: TestClient) -> None:
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    tokens = r.json()
    payload = jwt.decode(
        tokens["access_token"], settings.SECRET_KEY, algorithms=[ALGORITHM]
    )
    assert "sub" in payload
    assert "exp" in payload
    assert payload["type"] == "access"


def test_login_access_token_expiry_configured(client: TestClient) -> None:
    """Verify access token expiry is set to 8 hours (480 minutes)."""
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 480


def test_login_refresh_token_has_correct_type(client: TestClient) -> None:
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    tokens = r.json()
    payload = jwt.decode(
        tokens["refresh_token"], settings.SECRET_KEY, algorithms=[ALGORITHM]
    )
    assert payload["type"] == "refresh"


def test_refresh_token_returns_new_access_token(client: TestClient) -> None:
    # First login
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    tokens = r.json()
    refresh_token = tokens["refresh_token"]

    # Use refresh token
    r = client.post(
        f"{settings.API_V1_STR}/login/refresh-token",
        json={"refresh_token": refresh_token},
    )
    assert r.status_code == 200
    new_tokens = r.json()
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens


def test_test_token_endpoint_validates_token(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    r = client.post(
        f"{settings.API_V1_STR}/login/test-token", headers=superuser_token_headers
    )
    assert r.status_code == 200
    result = r.json()
    assert "email" in result


def test_refresh_token_rejected_as_access_token(client: TestClient) -> None:
    """Verify that a refresh token cannot be used in place of an access token."""
    login_data = {
        "username": settings.FIRST_SUPERUSER,
        "password": settings.FIRST_SUPERUSER_PASSWORD,
    }
    r = client.post(f"{settings.API_V1_STR}/login/access-token", data=login_data)
    tokens = r.json()
    refresh_token = tokens["refresh_token"]

    # Try to use refresh token as an access token on a protected endpoint
    r = client.post(
        f"{settings.API_V1_STR}/login/test-token",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )
    assert r.status_code == 403
    assert r.json()["detail"] == "Could not validate credentials"
