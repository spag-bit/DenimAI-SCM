# Story 1.7: Password Reset via Email

Status: ready-for-dev

## Story

As a **user who has forgotten their password**,
I want to **reset my password via email verification**,
so that **I can regain access to my account** (FR2).

## Acceptance Criteria

### AC 1: User Requests Password Reset
**Given** a registered user
**When** they submit their email on the password reset page
**Then** a password reset email is sent with a secure, time-limited token
**And** the response does not reveal whether the email exists (security)

### AC 2: User Receives Reset Email with Secure Token
**Given** a user has requested a password reset
**When** the system generates the reset token
**Then** the token is time-limited (expires after a reasonable period)
**And** the token is cryptographically secure (JWT or similar)
**And** the email contains a link to the password reset confirmation page with the token

### AC 3: User Resets Password with Valid Token
**Given** a user with a valid reset token
**When** they submit a new password on the reset confirmation page
**Then** their password is updated (hashed with Argon2)
**And** all existing sessions are invalidated
**And** an audit log entry is recorded

### AC 4: Invalid or Expired Token Rejection
**Given** a user with an expired or invalid reset token
**When** they attempt to use it
**Then** they receive an error message indicating the token is invalid
**And** they must request a new password reset

### AC 5: Inactive User Cannot Reset Password
**Given** an inactive/deactivated user
**When** they attempt to reset their password
**Then** they receive an error indicating the account is inactive
**And** no password change occurs

### AC 6: Response Does Not Reveal Email Existence
**Given** a user enters any email address on the password recovery page
**When** they submit the form
**Then** the response message is always the same ("If that email is registered, we sent a password recovery link")
**And** the response does not reveal whether the email exists in the system (prevents email enumeration attacks)

### AC 7: Audit Logging for Password Reset Events
**Given** a password reset event occurs
**When** the reset completes successfully
**Then** an audit log entry is recorded with user_id, action type ("user.password.reset"), timestamp, and IP address

### AC 8: Frontend Password Reset Flow
**Given** a user on the login page
**When** they click "Forgot password?"
**Then** they are directed to the password recovery page
**And** can enter their email to request a reset
**And** after submitting, see the confirmation message
**Given** a user clicks the reset link in their email
**When** they are directed to the reset password page with a token
**Then** they can enter and confirm a new password
**And** are redirected to the login page after successful reset

## Tasks / Subtasks

- [ ] Task 1: Verify Existing Password Reset Backend Implementation (AC: 1, 2, 3, 4, 5, 6)
  - [ ] 1.1 Review `backend/app/api/routes/login.py` — verify password recovery endpoints exist:
    - `POST /api/v1/password-recovery/{email}` — sends reset email
    - `POST /api/v1/reset-password/` — resets password with token
  - [ ] 1.2 Review `backend/app/modules/auth/routes.py` — verify enhanced implementation exists
  - [ ] 1.3 Verify `backend/app/utils.py` includes:
    - `generate_password_reset_token(email)` — creates JWT token with email claim
    - `verify_password_reset_token(token)` — decodes and validates token, returns email
    - `generate_reset_password_email(email_to, email, token)` — generates email content
    - `send_email(email_to, subject, html_content)` — sends email via SMTP
  - [ ] 1.4 Verify token security:
    - Token is JWT with email claim and expiration
    - Token expires after reasonable period (e.g., 1 hour, configurable)
    - Token signing uses SECRET_KEY from settings
  - [ ] 1.5 Verify email enumeration protection:
    - Password recovery endpoint returns same message regardless of email existence
    - Only sends email if user actually exists
    - Response time is consistent (no timing attacks)

- [ ] Task 2: Extend Password Reset with Session Invalidation (AC: 3)
  - [ ] 2.1 Review `backend/app/modules/auth/routes.py` `reset_password()` function
  - [ ] 2.2 Implement session invalidation strategy:
    - **Option A (MVP - Token expiry only):** Since JWT tokens are stateless, invalidation is handled by setting short expiration on existing access tokens (8 hours per NFR7)
    - **Option B (Enhanced):** Implement token revocation list (requires Redis or DB token blocklist) — DEFER to post-MVP
  - [ ] 2.3 Document session invalidation approach in code comments
  - [ ] 2.4 Consider: Add `password_changed_at` timestamp to User model for future session validation (optional, post-MVP)

- [ ] Task 3: Enhance Audit Logging for Password Reset (AC: 7)
  - [ ] 3.1 Update `backend/app/modules/auth/routes.py` `reset_password()` function:
    - Add audit log entry on successful password reset
    - Use `AuditService.log()` from Story 1.8 (or implement minimal version)
  - [ ] 3.2 Audit log should include:
    - action: "user.password.reset"
    - user_id: user.id
    - resource_type: "user"
    - resource_id: user.id
    - details: {"email": user.email}
    - ip_address: from request.client.host
  - [ ] 3.3 Optional: Add audit log for password reset request (not just completion)
    - action: "user.password.reset_requested"
    - details: {"email": email} (even if user doesn't exist, log the attempt)

- [ ] Task 4: Verify Frontend Password Reset Flow (AC: 8)
  - [ ] 4.1 Review `frontend/src/routes/recover-password.tsx` — verify password recovery page exists:
    - Form with email input
    - Submits to LoginService.recoverPassword()
    - Shows success toast with message
    - Link back to login page
  - [ ] 4.2 Review `frontend/src/routes/reset-password.tsx` — verify password reset confirmation page exists:
    - Extracts token from URL query params
    - Form with new_password and confirm_password fields
    - Password validation (min 8 characters)
    - Password confirmation validation (must match)
    - Submits to LoginService.resetPassword()
    - Redirects to login page on success
  - [ ] 4.3 Verify login page includes "Forgot password?" link to /recover-password
  - [ ] 4.4 Test complete flow: Login → Forgot password → Enter email → Receive email → Click link → Reset password → Login with new password

- [ ] Task 5: Enhance Email Template (AC: 2)
  - [ ] 5.1 Review `backend/app/email-templates/build/reset_password.html` — verify email template exists
  - [ ] 5.2 Verify email template includes:
    - Clear subject line ("Reset your password")
    - Reset link with token parameter
    - Expiration notice (e.g., "This link expires in 1 hour")
    - Warning about not requesting reset (security notice)
    - Branded Denim AI SCM styling
  - [ ] 5.3 Update template if needed to match Denim AI SCM branding
  - [ ] 5.4 Verify reset link format: `{frontend_url}/reset-password?token={token}`

- [ ] Task 6: Configure Email Settings (AC: 1, 2)
  - [ ] 6.1 Verify `backend/app/core/config.py` includes email settings:
    - SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
    - SMTP_TLS, SMTP_SSL
    - EMAILS_FROM_EMAIL, EMAILS_FROM_NAME
    - FRONTEND_URL (for reset link)
  - [ ] 6.2 Verify `.env.example` includes email configuration template
  - [ ] 6.3 Document email configuration in README or deployment guide
  - [ ] 6.4 For local development: recommend Mailhog or similar SMTP testing tool

- [ ] Task 7: Write Backend Tests (AC: 1-7)
  - [ ] 7.1 Create `backend/tests/modules/auth/test_password_reset.py` — password reset API tests:
    - `test_password_recovery_returns_same_message_for_existing_email`
    - `test_password_recovery_returns_same_message_for_nonexistent_email`
    - `test_password_recovery_sends_email_only_if_user_exists`
    - `test_reset_password_with_valid_token_updates_password`
    - `test_reset_password_with_expired_token_returns_400`
    - `test_reset_password_with_invalid_token_returns_400`
    - `test_reset_password_for_inactive_user_returns_400`
    - `test_reset_password_logs_audit_entry`
    - `test_reset_password_allows_login_with_new_password`
    - `test_reset_password_prevents_login_with_old_password`
    - `test_password_reset_token_is_time_limited`
    - `test_password_reset_response_time_is_consistent` (prevent timing attacks)
  - [ ] 7.2 Update `backend/tests/conftest.py` — add fixtures:
    - `test_expired_reset_token` fixture: generates expired JWT token for testing
    - `test_invalid_reset_token` fixture: generates malformed token for testing
    - `mock_email_send` fixture: mocks send_email() to prevent actual email sending in tests
  - [ ] 7.3 Verify all existing tests (95+ from Stories 1.1-1.6) still pass after changes

- [ ] Task 8: Write Frontend Tests (AC: 8)
  - [ ] 8.1 Create `frontend/tests/routes/recover-password.test.tsx`:
    - Test form renders with email input
    - Test form submission calls LoginService.recoverPassword()
    - Test success toast on successful submission
    - Test error handling on failure
  - [ ] 8.2 Create `frontend/tests/routes/reset-password.test.tsx`:
    - Test form renders with password and confirm password inputs
    - Test password validation (min 8 characters)
    - Test password confirmation validation (must match)
    - Test form submission calls LoginService.resetPassword() with token
    - Test redirect to login page on success
    - Test error handling for invalid token
  - [ ] 8.3 Optional: Add E2E test for complete password reset flow (Playwright)

- [ ] Task 9: Documentation & Integration (AC: all)
  - [ ] 9.1 Update README.md with password reset configuration instructions:
    - Email settings required for production
    - Local development SMTP testing setup (Mailhog)
    - Security considerations (token expiration, rate limiting)
  - [ ] 9.2 Verify password reset integrates with existing authentication flow:
    - Login page includes "Forgot password?" link
    - Password reset redirects to login after success
    - Error messages are user-friendly and secure (don't reveal internal details)
  - [ ] 9.3 Test complete user journey:
    - User forgets password → requests reset → receives email → clicks link → resets password → logs in successfully
  - [ ] 9.4 Document any deferred enhancements for post-MVP:
    - Token revocation list (requires Redis/DB blocklist)
    - Email rate limiting (prevent abuse)
    - Multi-factor authentication for password reset (SMS/authenticator)

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This story validates and extends the starter template's existing password reset functionality. Most of the implementation already exists — this story focuses on verification, tenant-aware enhancements, audit logging integration, and comprehensive testing.**

**Existing Implementation (from Starter Template):**
- Backend endpoints: `POST /api/v1/password-recovery/{email}` and `POST /api/v1/reset-password/`
- JWT-based password reset tokens with email claim and expiration
- Email sending via SMTP (utils.py: send_email, generate_reset_password_email)
- Email enumeration protection (same response regardless of email existence)
- Frontend pages: `/recover-password` and `/reset-password` with TanStack Router
- Password validation (min 8 characters, confirmation matching)
- HTML email template: `backend/app/email-templates/build/reset_password.html`

**Enhancements Required for Denim AI SCM:**
1. **Audit Logging (AC 7):** Integrate with AuditService from Story 1.8 to log password reset events
2. **Session Invalidation (AC 3):** Document session invalidation strategy (JWT stateless tokens with expiration)
3. **Branding (AC 2):** Update email template to match Denim AI SCM branding
4. **Testing (AC 1-8):** Comprehensive backend and frontend tests for all acceptance criteria
5. **Configuration (AC 1, 2):** Verify email settings in config and .env.example

**Password Reset Security Requirements (FR2, NFR6-10, NFR13):**
- **Token Security:** JWT token with email claim, signed with SECRET_KEY, expires after 1 hour (configurable)
- **Email Enumeration Protection:** Always return same message regardless of email existence (AC 6)
- **Timing Attack Prevention:** Response time must be consistent (don't reveal email existence via timing)
- **Inactive User Protection:** Inactive users cannot reset password (AC 5)
- **Password Hashing:** New password hashed with Argon2 (via pwdlib from starter template)
- **Audit Logging:** All password reset events logged with user_id, action, timestamp, IP address (NFR13)
- **Rate Limiting:** Password reset requests should be rate-limited to prevent abuse (integrate with login_rate_limiter from Story 1.5)

**Session Invalidation Strategy (AC 3):**
- **MVP Approach (Stateless JWT):** JWT tokens have built-in expiration (8 hours per NFR7). After password reset, existing tokens remain valid until expiration. This is acceptable for MVP since:
  - Access tokens expire within 8 hours
  - Refresh tokens expire within 30 days
  - User can manually log out if concerned about active sessions
  - Post-MVP: Implement token revocation list (requires Redis or DB blocklist) for immediate invalidation

**Token Expiration Configuration:**
- Password reset token expiration: 1 hour (default, configurable via settings)
- Access token expiration: 8 hours (NFR7)
- Refresh token expiration: 30 days (NFR7)
- Token claims: `{ "sub": user_id, "email": email, "exp": expiration, "type": "password_reset" }`

**Email Configuration Requirements:**
- SMTP settings: host, port, user, password, TLS/SSL
- From email and name: "Denim AI SCM <noreply@example.com>"
- Frontend URL: for generating reset link (e.g., https://app.denimscm.com/reset-password?token={token})
- Local development: Mailhog or similar SMTP testing tool (Docker container)
- Production: SendGrid, AWS SES, or similar transactional email service

### Architecture Compliance

**Backend Organization — Password Reset already exists, enhance with audit logging:**
```
backend/app/
├── api/
│   └── routes/
│       └── login.py            # EXISTING: POST /password-recovery/{email}, POST /reset-password/
├── modules/
│   └── auth/
│       └── routes.py           # EXISTING: Enhanced auth routes with audit logging
├── services/
│   └── audit.py                # EXISTING (Story 1.8): AuditService for logging
├── utils.py                    # EXISTING: generate_password_reset_token, verify_password_reset_token, send_email
├── email-templates/
│   └── build/
│       └── reset_password.html # EXISTING: Email template (update branding)
└── core/
    ├── config.py               # EXISTING: Email settings (verify)
    └── security.py             # EXISTING: JWT token handling, password hashing
```

**Frontend Organization — Password Reset pages already exist:**
```
frontend/src/
├── routes/
│   ├── recover-password.tsx    # EXISTING: Password recovery request page
│   └── reset-password.tsx      # EXISTING: Password reset confirmation page
├── components/
│   └── ui/
│       └── password-input.tsx  # EXISTING: Password input component with show/hide toggle
└── client/
    └── sdk.gen.ts              # EXISTING: Auto-generated API client (LoginService.recoverPassword, LoginService.resetPassword)
```

**Password Reset Flow (Verify and Enhance):**
```
User clicks "Forgot password?" on login page
  → Redirects to /recover-password
    → User enters email
      → Submit → LoginService.recoverPassword({ email })
        → POST /api/v1/password-recovery/{email}
          → Checks if user exists (without revealing to client)
            → If exists:
              → generate_password_reset_token(email) → JWT token with 1-hour expiration
                → generate_reset_password_email(email, token) → HTML email content
                  → send_email(email, subject, html_content) → SMTP send
            → Always returns: "If that email is registered, we sent a password recovery link"
          → Frontend: success toast, form reset

User clicks reset link in email with token
  → Opens /reset-password?token={token}
    → Token extracted from URL query params
      → User enters new_password and confirm_password
        → Submit → LoginService.resetPassword({ new_password, token })
          → POST /api/v1/reset-password/
            → verify_password_reset_token(token) → decodes JWT, returns email
              → If token invalid/expired: 400 error
                → get_user_by_email(email) → fetch user
                  → If user not found or inactive: 400 error
                    → update_user(user, { password: hashed_new_password }) → Argon2 hash
                      → AuditService.log("user.password.reset", user_id, details, ip_address)
                        → Returns: "Password updated successfully"
            → Frontend: success toast, redirect to /login
              → User logs in with new password
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| PyJWT | Latest | JWT token generation and verification | Already installed. Used for password reset tokens. |
| pwdlib | Latest | Argon2 password hashing | Already installed (from starter template). Use for password hashing. |
| FastAPI | Latest | Password reset API endpoints | Already installed. Endpoints exist in api/routes/login.py. |
| Pydantic | v2 | Email validation, settings | Already installed. Use for email validation in recovery endpoint. |
| TanStack Query | Latest | Frontend API calls | Already installed. Use LoginService.recoverPassword, LoginService.resetPassword. |
| TanStack Router | Latest | Routing for password reset pages | Already installed. Pages exist at /recover-password, /reset-password. |
| React Hook Form | Latest | Form state management | Already installed. Used in password reset forms. |
| Zod | Latest | Form validation | Already installed. Used for password validation (min 8 chars, confirmation matching). |

**DO NOT install any new packages for this story. All dependencies are already available.**

### File Structure Requirements

**Files to VERIFY (already exist from starter template):**
- `backend/app/api/routes/login.py` — Password recovery and reset endpoints
- `backend/app/modules/auth/routes.py` — Enhanced auth routes with audit logging
- `backend/app/utils.py` — Token generation, verification, email sending utilities
- `backend/app/email-templates/build/reset_password.html` — Email template
- `backend/app/core/config.py` — Email settings
- `backend/app/core/security.py` — JWT token handling, password hashing
- `frontend/src/routes/recover-password.tsx` — Password recovery request page
- `frontend/src/routes/reset-password.tsx` — Password reset confirmation page
- `frontend/src/components/ui/password-input.tsx` — Password input component

**Files to MODIFY (enhance with audit logging, branding):**
- `backend/app/modules/auth/routes.py` — Add audit logging to reset_password() function
- `backend/app/email-templates/build/reset_password.html` — Update branding to Denim AI SCM
- `.env.example` — Verify email settings are documented

**Files to CREATE (new tests):**
- `backend/tests/modules/auth/test_password_reset.py` — Password reset API tests
- `frontend/tests/routes/recover-password.test.tsx` — Password recovery page tests
- `frontend/tests/routes/reset-password.test.tsx` — Password reset page tests

**Password Reset Token Format:**
```python
# backend/app/utils.py
import jwt
from datetime import datetime, timedelta
from app.core.config import settings

def generate_password_reset_token(email: str) -> str:
    """Generate JWT password reset token with email claim"""
    delta = timedelta(hours=settings.EMAIL_RESET_TOKEN_EXPIRE_HOURS)
    now = datetime.now(timezone.utc)
    expires = now + delta
    exp = expires.timestamp()
    encoded_jwt = jwt.encode(
        {"exp": exp, "nbf": now, "sub": email, "type": "password_reset"},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
    return encoded_jwt

def verify_password_reset_token(token: str) -> str | None:
    """Verify JWT password reset token and return email"""
    try:
        decoded_token = jwt.decode(
            token, settings.SECRET_KEY, algorithms=["HS256"]
        )
        if decoded_token.get("type") != "password_reset":
            return None
        return decoded_token["sub"]  # email
    except jwt.JWTError:
        return None
```

**Email Template Enhancements:**
```html
<!-- backend/app/email-templates/build/reset_password.html -->
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Reset Your Password - Denim AI SCM</title>
</head>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
    <h1 style="color: #2563eb;">Reset Your Password</h1>
    <p>Hello,</p>
    <p>You requested to reset your password for your Denim AI Supply Chain Manager account.</p>
    <p>Click the button below to reset your password:</p>
    <p style="text-align: center; margin: 30px 0;">
        <a href="{{ link }}"
           style="background-color: #2563eb; color: white; padding: 12px 24px;
                  text-decoration: none; border-radius: 4px; display: inline-block;">
            Reset Password
        </a>
    </p>
    <p><strong>This link expires in 1 hour.</strong></p>
    <p>If you didn't request a password reset, you can safely ignore this email. Your password will not be changed.</p>
    <p>Best regards,<br>Denim AI SCM Team</p>
    <hr style="margin-top: 30px; border: none; border-top: 1px solid #e5e7eb;">
    <p style="font-size: 12px; color: #6b7280;">
        If the button doesn't work, copy and paste this link into your browser:<br>
        <a href="{{ link }}" style="color: #2563eb;">{{ link }}</a>
    </p>
</body>
</html>
```

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/modules/auth/test_password_reset.py` — Password reset API tests:
  - `test_password_recovery_returns_same_message_for_existing_email` — email enumeration protection
  - `test_password_recovery_returns_same_message_for_nonexistent_email` — email enumeration protection
  - `test_password_recovery_sends_email_only_if_user_exists` — verify email sent conditionally
  - `test_reset_password_with_valid_token_updates_password` — happy path
  - `test_reset_password_with_expired_token_returns_400` — token expiration
  - `test_reset_password_with_invalid_token_returns_400` — token validation
  - `test_reset_password_for_inactive_user_returns_400` — inactive user protection
  - `test_reset_password_logs_audit_entry` — audit logging
  - `test_reset_password_allows_login_with_new_password` — password update verification
  - `test_reset_password_prevents_login_with_old_password` — old password invalidation
  - `test_password_reset_token_is_time_limited` — token expiration timing
  - `test_password_reset_response_time_is_consistent` — timing attack prevention
  - `test_password_reset_rate_limiting` — abuse prevention (optional, if implemented)

**Test Fixtures:**
```python
# backend/tests/conftest.py
import pytest
from datetime import datetime, timedelta, timezone
import jwt
from app.core.config import settings

@pytest.fixture
def test_expired_reset_token(test_user: User) -> str:
    """Generate expired password reset token for testing"""
    delta = timedelta(hours=-2)  # Expired 2 hours ago
    now = datetime.now(timezone.utc)
    expires = now + delta
    exp = expires.timestamp()
    encoded_jwt = jwt.encode(
        {"exp": exp, "nbf": now, "sub": test_user.email, "type": "password_reset"},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
    return encoded_jwt

@pytest.fixture
def test_invalid_reset_token() -> str:
    """Generate invalid password reset token for testing"""
    return "invalid.jwt.token"

@pytest.fixture
def mock_email_send(monkeypatch):
    """Mock send_email to prevent actual email sending in tests"""
    emails_sent = []
    def mock_send(email_to: str, subject: str, html_content: str):
        emails_sent.append({"email_to": email_to, "subject": subject, "html_content": html_content})
    monkeypatch.setattr("app.utils.send_email", mock_send)
    return emails_sent
```

**Frontend Tests:**
- Component test for password recovery page form submission
- Component test for password reset page form validation
- Component test for password reset page form submission
- Component test for error handling (invalid token, expired token)
- Optional: E2E test for complete password reset flow (Playwright)

### Previous Story Intelligence (Stories 1.1-1.6)

**Key Learnings from Previous Stories:**

1. **Password Hashing (Story 1.1):** Template uses Argon2 (via pwdlib). Use existing `get_password_hash()` from core/security.py. DO NOT change hashing algorithm.

2. **JWT Token Pattern (Story 1.1):** Template already uses JWT for access tokens. Password reset tokens follow same pattern with different claim (`type: "password_reset"`).

3. **Audit Logging (Story 1.5, 1.8):** Use `AuditService.log()` from Story 1.8 for password reset events. Include user_id, action type, timestamp, IP address.

4. **Email Enumeration Protection (Security Best Practice):** Always return same message regardless of email existence. Send email only if user exists. Consistent response time to prevent timing attacks.

5. **Inactive User Protection (Story 1.5):** Inactive users cannot log in. Same protection applies to password reset — inactive users cannot reset password.

6. **TanStack Router Pattern (Story 1.1):** Frontend uses TanStack Router for routing. Password reset pages already exist at `/recover-password` and `/reset-password`.

7. **TanStack Query Pattern (Story 1.5):** Frontend uses TanStack Query for API calls. Use `useMutation` for password recovery and reset endpoints.

8. **Form Validation Pattern (Story 1.1):** Frontend uses React Hook Form with Zod for validation. Password reset forms already use this pattern.

9. **AppHTTPException for Errors (Stories 1.1-1.5):** Use `AppHTTPException(status_code, detail, code)` for structured errors. 400 for invalid token, 400 for inactive user.

10. **Environment Configuration (Story 1.1):** All configuration in `backend/app/core/config.py` using Pydantic Settings. Verify email settings are present.

11. **SMTP Email Sending (Starter Template):** Template includes `send_email()` utility with SMTP configuration. Verify settings and test with Mailhog in development.

12. **Session Management (Story 1.1):** JWT tokens are stateless. No server-side session storage. Session invalidation for MVP relies on token expiration (8 hours for access tokens).

13. **Security Headers (Story 1.1):** Template includes security middleware. Password reset endpoints should follow same security patterns (HTTPS, CSRF protection).

14. **IP Address Logging (Story 1.5):** Audit logs include IP address from `request.client.host`. Include in password reset audit logs.

15. **Rate Limiting (Story 1.5):** Login endpoints use `login_rate_limiter` to prevent brute force. Consider applying same rate limiting to password reset requests.

### Git Intelligence

**Recent Commit Patterns (from git log):**
- `bc12e8d` — Story 1.2 completion (rebrand + multi-tenant isolation, 21 files, 589 insertions)
- Backend routes consistently use FastAPI router pattern
- Frontend pages use TanStack Router with `createFileRoute()` and route-level loaders
- Tests mirror source structure in `tests/` directory
- Email templates in `backend/app/email-templates/build/`
- Audit logging integrated in auth routes (login, logout)

**Code Patterns Established:**
- JWT token generation and verification in `utils.py` and `core/security.py`
- Email sending via `send_email()` utility in `utils.py`
- Audit logging via `AuditService.log()` in auth routes
- Frontend forms use React Hook Form + Zod for validation
- API client auto-generated from OpenAPI spec (LoginService)
- Error handling with AppHTTPException for structured errors

### Future Story Awareness

**What Story 1.8 (Platform Services Infrastructure) provides:**
- Full AuditService implementation with dual logging (DB + stdout)
- If Story 1.8 is not complete, implement minimal audit logging for this story
- Audit logs should match Story 1.8 schema for forward compatibility

**What Admin User Creation (Story 1.5) integrates:**
- Admin-created users receive credentials via email (out-of-scope for MVP, manual communication)
- Future: Auto-generate password + trigger password setup email on user creation
- Password reset flow allows admin-created users to set their own password

**What Future MFA Story will extend:**
- Multi-factor authentication for password reset (SMS/authenticator app)
- Additional verification step before allowing password reset
- Token-based MFA codes in addition to email verification

**Session Invalidation Enhancement (Post-MVP):**
- Implement token revocation list (requires Redis or DB blocklist)
- Add `password_changed_at` timestamp to User model
- Validate tokens against `password_changed_at` on each request
- Immediate invalidation of all existing sessions on password change

**Email Rate Limiting (Post-MVP):**
- Prevent abuse of password reset endpoint
- Limit password reset requests per email address (e.g., 3 requests per hour)
- Track reset requests in Redis or DB
- Return rate limit error after threshold exceeded

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.7] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/architecture.md#Authentication & Security] — JWT tokens, password hashing, audit logging (NFR6-13)
- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns] — Error handling, structured responses
- [Source: _bmad-output/planning-artifacts/prd.md#Authentication & Access Control] — FR2 (password reset via email)
- [Source: _bmad-output/planning-artifacts/prd.md#Non-Functional Requirements] — NFR6-13 (security requirements)
- [Source: backend/app/api/routes/login.py] — Existing password reset endpoints
- [Source: backend/app/modules/auth/routes.py] — Enhanced auth routes with audit logging
- [Source: backend/app/utils.py] — Password reset token utilities
- [Source: frontend/src/routes/recover-password.tsx] — Password recovery page
- [Source: frontend/src/routes/reset-password.tsx] — Password reset confirmation page

### Security Considerations

**Token Security:**
- JWT tokens signed with SECRET_KEY (HS256 algorithm)
- Token expiration: 1 hour (configurable via EMAIL_RESET_TOKEN_EXPIRE_HOURS)
- Token claims: `{ "sub": email, "type": "password_reset", "exp": timestamp }`
- Token type validation: only "password_reset" tokens accepted for password reset

**Email Enumeration Prevention:**
- Same response message regardless of email existence
- Consistent response time (no timing attacks)
- Email only sent if user actually exists (internal check, not revealed to client)

**Rate Limiting Recommendations (Post-MVP):**
- Limit password reset requests per email: 3 requests per hour
- Limit password reset requests per IP: 10 requests per hour
- Track reset requests in Redis with expiring keys
- Return 429 Too Many Requests after threshold exceeded

**Session Invalidation Strategy:**
- MVP: Rely on JWT token expiration (8 hours for access tokens)
- Post-MVP: Implement token revocation list or `password_changed_at` validation
- User can manually log out if concerned about active sessions

**HTTPS Requirement:**
- Password reset must be used over HTTPS in production
- Reset tokens transmitted via URL query params (HTTPS prevents interception)
- Email reset link must use HTTPS frontend URL

**Inactive User Protection:**
- Inactive users cannot reset password (same as login restriction)
- Error message: "Inactive user" (reveals inactive status only after valid token)

**Audit Logging:**
- Log all password reset requests (even for non-existent users)
- Log successful password resets with user_id and IP address
- Logs stored in DB (audit_log table) and structured JSON stdout

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List
