import threading
import time
from collections import defaultdict


class LoginRateLimiter:
    """In-memory rate limiter for login attempts.

    Tracks failed login attempts per email using timestamps.
    Max 5 attempts per 5-minute window.
    Thread-safe via a lock around all state mutations.
    """

    def __init__(self, max_attempts: int = 5, window_seconds: int = 300):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, list[float]] = defaultdict(list)
        self._lock = threading.Lock()

    def _cleanup(self, email: str) -> None:
        """Remove expired timestamps for an email."""
        cutoff = time.monotonic() - self.window_seconds
        self._attempts[email] = [
            t for t in self._attempts[email] if t > cutoff
        ]
        if not self._attempts[email]:
            del self._attempts[email]

    def is_rate_limited(self, email: str) -> bool:
        """Check if the email is currently rate-limited."""
        with self._lock:
            self._cleanup(email)
            return len(self._attempts.get(email, [])) >= self.max_attempts

    def record_failed_attempt(self, email: str) -> None:
        """Record a failed login attempt for the email."""
        with self._lock:
            self._cleanup(email)
            self._attempts[email].append(time.monotonic())

    def reset(self, email: str) -> None:
        """Reset the counter for an email (called on successful login)."""
        with self._lock:
            self._attempts.pop(email, None)


# Singleton instance
login_rate_limiter = LoginRateLimiter()
