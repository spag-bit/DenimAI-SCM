from fastapi.testclient import TestClient

from app.core.config import settings


def test_logout_with_valid_token_returns_200(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    r = client.post(
        f"{settings.API_V1_STR}/logout", headers=superuser_token_headers
    )
    assert r.status_code == 200
    assert r.json()["message"] == "Logged out successfully"


def test_logout_without_token_returns_401(client: TestClient) -> None:
    r = client.post(f"{settings.API_V1_STR}/logout")
    assert r.status_code == 401
