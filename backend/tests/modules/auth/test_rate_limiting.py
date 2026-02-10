from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.rate_limit import login_rate_limiter
from tests.utils.utils import random_email


def test_rate_limit_after_5_failed_attempts(client: TestClient) -> None:
    """Verify that the 6th login attempt is rate-limited after 5 failures."""
    email = random_email()
    # Reset any existing state
    login_rate_limiter.reset(email)

    # Make 5 failed login attempts
    for i in range(5):
        r = client.post(
            f"{settings.API_V1_STR}/login/access-token",
            data={"username": email, "password": f"wrong_password_{i}A"},
        )
        assert r.status_code == 400, f"Attempt {i+1} should return 400"

    # 6th attempt should be rate-limited
    r = client.post(
        f"{settings.API_V1_STR}/login/access-token",
        data={"username": email, "password": "wrong_password_A1"},
    )
    assert r.status_code == 429
    body = r.json()
    assert "Too many login attempts" in body["detail"]
    assert body["code"] == "RATE_LIMITED"

    # Cleanup
    login_rate_limiter.reset(email)


def test_rate_limit_resets_on_successful_login(client: TestClient) -> None:
    """Verify that successful login resets the rate limit counter."""
    # Use superuser for successful login
    email = settings.FIRST_SUPERUSER
    login_rate_limiter.reset(email)

    # Make 3 failed attempts
    for i in range(3):
        client.post(
            f"{settings.API_V1_STR}/login/access-token",
            data={"username": email, "password": f"wrong_{i}A"},
        )

    # Successful login should reset counter
    r = client.post(
        f"{settings.API_V1_STR}/login/access-token",
        data={
            "username": email,
            "password": settings.FIRST_SUPERUSER_PASSWORD,
        },
    )
    assert r.status_code == 200

    # Should NOT be rate-limited (counter was reset)
    assert not login_rate_limiter.is_rate_limited(email)


def test_rate_limiter_unit_is_rate_limited() -> None:
    """Unit test for the rate limiter logic."""
    limiter = login_rate_limiter
    test_email = "unit_test@example.com"
    limiter.reset(test_email)

    # Not rate-limited initially
    assert not limiter.is_rate_limited(test_email)

    # Record 5 failed attempts
    for _ in range(5):
        limiter.record_failed_attempt(test_email)

    # Now should be rate-limited
    assert limiter.is_rate_limited(test_email)

    # Reset should clear
    limiter.reset(test_email)
    assert not limiter.is_rate_limited(test_email)
