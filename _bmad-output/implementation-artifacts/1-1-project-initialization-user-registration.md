# Story 1.1: Project Initialization & User Registration

Status: ready-for-dev

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **new user**,
I want to **register an account and log in with my email and password**,
so that **I can access the platform securely**.

## Acceptance Criteria

### AC 1: Project Foundation Initialized
**Given** the Official Full-Stack FastAPI Template has been cloned and configured
**When** `docker compose up` is run
**Then** the full stack starts successfully: FastAPI backend, React frontend, PostgreSQL database, Traefik reverse proxy
**And** the frontend is accessible at the configured URL
**And** the backend API docs are accessible at `/docs`
**And** Alembic migrations run successfully on startup

### AC 2: User Registration
**Given** a visitor on the registration page
**When** they submit a registration form with valid email and password
**Then** a new user account is created with bcrypt-hashed password
**And** the user receives confirmation of successful registration
**And** the response follows the structured JSON format with camelCase fields

### AC 3: User Login & Session Persistence
**Given** a registered user
**When** they submit valid email and password on the login page
**Then** they receive a JWT access token (8-hour expiry) and refresh token (30-day expiry)
**And** the session persists across browser sessions until logout or token expiry (FR3)
**And** subsequent API requests include the JWT in the Authorization header

### AC 4: User Logout
**Given** a user with an active session
**When** they click logout
**Then** the session is terminated and they are redirected to the login page
**And** the JWT is cleared from client storage

### AC 5: Login Rate Limiting
**Given** a user submits invalid credentials
**When** 5 failed attempts occur within 5 minutes for the same account
**Then** further login attempts are rate-limited for that account (NFR10)
**And** the user receives an appropriate error message indicating rate limiting

### AC 6: Authentication Audit Logging
**Given** a login or registration event
**When** the action completes (success or failure)
**Then** an audit log entry is recorded with: user identity (or attempted email), action type, timestamp, and success/failure status (NFR13)
**And** the log is written to both the audit_log DB table and structured JSON stdout

## Tasks / Subtasks

- [ ] Task 1: Clone & Configure Full-Stack FastAPI Template (AC: 1)
  - [ ] 1.1 Clone the Official Full-Stack FastAPI Template from https://github.com/fastapi/full-stack-fastapi-template
  - [ ] 1.2 Configure `.env` with project name "Denim AI", database credentials, secret keys, SMTP placeholder settings
  - [ ] 1.3 Run `docker compose up` and verify all services start: FastAPI backend, React frontend, PostgreSQL, Traefik
  - [ ] 1.4 Verify frontend is accessible and backend API docs load at `/docs`
  - [ ] 1.5 Verify Alembic migrations run on startup and User table is created
  - [ ] 1.6 Review and understand the template's existing auth implementation (login, register, password reset flows)

- [ ] Task 2: Restructure for Multi-Module Architecture (AC: 1)
  - [ ] 2.1 Create backend module directory structure: `app/modules/auth/`, `app/modules/users/`, `app/services/`, `app/models/base.py`
  - [ ] 2.2 Move existing auth routes/logic from template's flat structure into `modules/auth/` (routes.py, schemas.py, service.py)
  - [ ] 2.3 Create frontend feature directory structure: `src/features/auth/components/`, `src/features/auth/hooks/`, `src/features/auth/pages/`
  - [ ] 2.4 Configure Pydantic `alias_generator = to_camel` on base schema class for camelCase JSON responses
  - [ ] 2.5 Verify the auto-generated API client still works after restructuring

- [ ] Task 3: Verify/Extend User Registration (AC: 2)
  - [ ] 3.1 Verify template's `POST /api/v1/users/signup` (or equivalent) endpoint works with email + password
  - [ ] 3.2 Confirm bcrypt password hashing is in place (template default)
  - [ ] 3.3 Ensure registration response follows structured camelCase JSON format
  - [ ] 3.4 Create/verify `RegisterPage` and `RegisterForm` components under `features/auth/pages/` and `features/auth/components/`
  - [ ] 3.5 Add email format validation and password strength requirements on frontend

- [ ] Task 4: Verify/Extend User Login & Session Persistence (AC: 3)
  - [ ] 4.1 Verify template's `POST /api/v1/login/access-token` (or equivalent) returns JWT
  - [ ] 4.2 Configure JWT access token expiry to 8 hours and refresh token expiry to 30 days
  - [ ] 4.3 Implement refresh token mechanism if not already in template
  - [ ] 4.4 Create/verify `LoginPage` and `LoginForm` components under `features/auth/`
  - [ ] 4.5 Store JWT in localStorage/httpOnly cookie for session persistence across browser sessions
  - [ ] 4.6 Configure API client to auto-inject JWT in Authorization header on all requests
  - [ ] 4.7 Set up Zustand `useAuthStore` for auth state management (token, current user, isAuthenticated)

- [ ] Task 5: Implement User Logout (AC: 4)
  - [ ] 5.1 Add logout action to `useAuthStore` that clears token and user state
  - [ ] 5.2 Create logout button/menu item in the app header/sidebar
  - [ ] 5.3 On logout: clear JWT from storage, reset Zustand stores, redirect to LoginPage
  - [ ] 5.4 Ensure TanStack Query cache is cleared on logout to prevent data leakage

- [ ] Task 6: Implement Login Rate Limiting (AC: 5)
  - [ ] 6.1 Create in-memory rate limiting middleware in `app/core/security.py` or `app/core/middleware.py`
  - [ ] 6.2 Track failed login attempts per email address: max 5 attempts per 5-minute window
  - [ ] 6.3 Return structured error response `{ "detail": "Too many login attempts", "code": "RATE_LIMITED" }` when threshold exceeded
  - [ ] 6.4 Reset counter on successful login
  - [ ] 6.5 Display rate-limit error message on frontend LoginForm

- [ ] Task 7: Implement Audit Logging Service (AC: 6)
  - [ ] 7.1 Create `audit_log` table model: id (UUID), tenant_id (nullable for pre-auth events), user_id (nullable), action, resource_type, resource_id, details (JSON), ip_address, timestamp
  - [ ] 7.2 Create Alembic migration for audit_log table
  - [ ] 7.3 Implement `AuditService` in `app/services/audit.py` with dual logging: write to DB table AND structured JSON to stdout
  - [ ] 7.4 Add audit logging to registration endpoint (success/failure)
  - [ ] 7.5 Add audit logging to login endpoint (success/failure, include IP)
  - [ ] 7.6 Add audit logging to logout endpoint

- [ ] Task 8: Write Tests (AC: 1-6)
  - [ ] 8.1 Set up test configuration: `tests/conftest.py` with test DB, test client fixtures
  - [ ] 8.2 Write registration tests: valid registration, duplicate email, invalid email format, weak password
  - [ ] 8.3 Write login tests: valid login, invalid credentials, JWT token validation, token expiry configuration
  - [ ] 8.4 Write logout tests: session termination
  - [ ] 8.5 Write rate limiting tests: verify 5th failed attempt triggers rate limit, verify reset after window
  - [ ] 8.6 Write audit logging tests: verify DB entries created, verify structured stdout output
  - [ ] 8.7 Verify Docker Compose `up` and `down` cycle works cleanly

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This is the foundational story. Every architectural decision here propagates to ALL 28 subsequent stories. Get it right.**

**Starter Template:**
- MUST initialize from: https://github.com/fastapi/full-stack-fastapi-template
- The template already provides: User model, JWT auth, password hashing, Docker Compose, Alembic, CI/CD, Traefik, auto-generated API client
- DO NOT rebuild auth from scratch — extend the template's existing implementation
- The template uses SQLModel (not raw SQLAlchemy) — all models must use SQLModel classes
- The template uses TanStack Router — do not install React Router

**Tech Stack (DO NOT deviate):**
- Backend: Python 3.12+, FastAPI, SQLModel (SQLAlchemy 2.0), Alembic, PostgreSQL
- Frontend: TypeScript, React 19+, Vite, TanStack Router, TanStack Query, Zustand, TanStack Form
- Styling: Tailwind CSS 4.x + shadcn/ui
- Testing: Pytest (backend), Playwright (E2E)
- Containerization: Docker Compose (dev + prod)

**Authentication Architecture:**
- JWT access token: 8-hour expiry (configurable via env var)
- Refresh token: 30-day expiry (configurable via env var)
- Password hashing: bcrypt (template default — verify, do not change)
- Token payload must include: `user_id`, `tenant_id` (tenant_id will be added in Story 1.2 — for now just `user_id` is sufficient, but design the JWT structure to be extensible)
- RBAC is NOT in this story — that comes in Story 1.3. Just basic auth here.
- Rate limiting: In-memory dictionary tracking `{email: [timestamps]}` — NOT Redis, NOT database. Simple `defaultdict(list)` with TTL cleanup.

**API Conventions (enforce from Day 1):**
- All endpoints under `/api/v1/` prefix
- JSON response fields: **camelCase** (via Pydantic `alias_generator = to_camel`)
- Error responses: `{ "detail": "...", "code": "ERROR_CODE", "field": "optional_field" }`
- Content-Type: `application/json` for all non-file responses
- ISO 8601 for all date/time fields: `"2026-02-08T14:30:00Z"`

**Security Requirements:**
- All communication over TLS 1.2+ (Traefik handles this in production)
- Passwords: minimum 8 characters (template may have its own policy — verify and align)
- Registration: do not reveal whether email already exists in error messages (return generic "registration failed" to prevent email enumeration)
- Rate limiting error: do not reveal exact remaining time, just "Too many attempts, try again later"

### Architecture Compliance

**Backend Organization — MUST follow this structure:**
```
backend/app/
├── core/              # Cross-cutting (config, db, deps, security) — template provides this
├── models/
│   └── base.py        # Will hold TenantModel in Story 1.2 — create file now with basic imports
├── modules/
│   ├── auth/          # Move template auth here
│   │   ├── routes.py
│   │   ├── schemas.py
│   │   └── service.py
│   └── users/         # Move template user CRUD here
│       ├── routes.py
│       ├── models.py  # User model
│       ├── schemas.py
│       └── service.py
└── services/
    └── audit.py       # NEW: AuditService
```

**Frontend Organization — MUST follow this structure:**
```
frontend/src/
├── features/
│   └── auth/
│       ├── components/  # LoginForm, RegisterForm
│       ├── hooks/       # useAuth, useLogin, useRegister
│       └── pages/       # LoginPage, RegisterPage
├── components/          # Shared UI (Layout, Sidebar, Header — basic shell)
├── hooks/               # Shared hooks (empty for now)
├── stores/
│   └── useAuthStore.ts  # Auth state management
├── lib/
│   ├── api.ts           # API client config
│   └── constants.ts     # App constants
└── routes/              # TanStack Router route tree
```

**CRITICAL: When restructuring the template, preserve ALL existing functionality. The template works out of the box — restructuring is about organization, not rewriting.**

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| FastAPI | Latest stable | Backend framework | Template provides |
| SQLModel | Latest stable | ORM (SQLAlchemy 2.0 wrapper) | Template provides — DO NOT use raw SQLAlchemy |
| Alembic | Latest stable | DB migrations | Template provides |
| python-jose[cryptography] | Latest | JWT encode/decode | Template provides |
| passlib[bcrypt] | Latest | Password hashing | Template provides |
| React | 19+ | Frontend framework | Template provides |
| TanStack Router | Latest | Type-safe routing | Template provides |
| TanStack Query | Latest | Server state management | Template provides |
| TanStack Form | Latest | Form state management | Install if not in template |
| Zustand | Latest | Client state management | Install — NOT in template |
| Tailwind CSS | 4.x | Utility-first CSS | Template provides |
| shadcn/ui | Latest | Component library | Template provides |

**DO NOT install:** React Router, Redux, MobX, Axios (use native fetch or template's client), Formik, styled-components, Material UI, Chakra UI

### File Structure Requirements

**Files to CREATE (new):**
- `backend/app/models/base.py` — Base model imports, prepare for TenantModel in Story 1.2
- `backend/app/services/audit.py` — AuditService with dual logging
- `backend/app/services/__init__.py`
- `backend/app/modules/__init__.py`
- `backend/app/modules/auth/__init__.py`
- `backend/app/modules/users/__init__.py`
- `frontend/src/stores/useAuthStore.ts` — Auth state (token, user, isAuthenticated, logout)
- `frontend/src/features/auth/` — Component/hook/page directories
- `alembic/versions/xxx_add_audit_log_table.py` — Migration for audit_log table

**Files to MODIFY (from template):**
- `backend/app/main.py` — Update router imports to point to new module paths
- `backend/app/core/config.py` — Add JWT_ACCESS_TOKEN_EXPIRE_HOURS=8, JWT_REFRESH_TOKEN_EXPIRE_DAYS=30
- `backend/app/core/security.py` — Add rate limiting logic (or create separate middleware.py)
- `backend/app/core/deps.py` — Verify get_current_user dependency works with restructured modules
- `.env` — Configure project-specific values
- `docker-compose.yml` — Verify/adjust service names if needed

**Files to MOVE (reorganize from template):**
- Template auth routes → `backend/app/modules/auth/routes.py`
- Template auth schemas → `backend/app/modules/auth/schemas.py`
- Template user models → `backend/app/modules/users/models.py`
- Template user routes → `backend/app/modules/users/routes.py`
- Template frontend login/register pages → `frontend/src/features/auth/pages/`

**Audit Log Table Schema:**
```sql
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenant(id) NULL,  -- nullable for pre-auth events
    user_id UUID REFERENCES user(id) NULL,       -- nullable for failed logins
    action VARCHAR(100) NOT NULL,                 -- e.g. 'user.login', 'user.register'
    resource_type VARCHAR(50),                    -- e.g. 'user', 'session'
    resource_id UUID,
    details JSONB,                                -- extra context (IP, user agent, etc.)
    ip_address VARCHAR(45),                       -- IPv4 or IPv6
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_audit_log_tenant_id ON audit_log(tenant_id);
CREATE INDEX ix_audit_log_user_id ON audit_log(user_id);
CREATE INDEX ix_audit_log_action ON audit_log(action);
CREATE INDEX ix_audit_log_created_at ON audit_log(created_at);
```

**Note:** `tenant_id` FK references `tenant(id)` — but Tenant table doesn't exist yet (Story 1.2). For this story, make `tenant_id` a UUID column WITHOUT the FK constraint. The FK will be added in Story 1.2's migration.

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/conftest.py` — Test database setup (separate test DB), test client fixture, authenticated user fixture
- `tests/modules/auth/test_routes.py` — Registration and login endpoint tests
- `tests/services/test_audit.py` — Audit logging service tests
- Test naming: `test_<action>_<expected_result>` (e.g., `test_register_with_valid_email_returns_201`)
- Use factory pattern for test data creation (`tests/factories.py`)
- All tests must be able to run in Docker: `docker compose exec backend pytest`

**Test Coverage Targets:**
- Auth routes: 100% of happy path + key error paths
- Rate limiting: verify threshold enforcement and window reset
- Audit logging: verify both DB persistence and stdout output

**Frontend Tests:**
- Component tests for LoginForm and RegisterForm (validation, submission)
- Playwright E2E: `tests/e2e/auth.spec.ts` — Full registration → login → logout flow
- E2E test should verify JWT is stored after login and cleared after logout

### Future Story Awareness

**What Story 1.2 (Multi-Tenant Data Isolation) will add:**
- Tenant table and TenantModel base class in `models/base.py`
- `tenant_id` column added to User table
- `get_tenant` dependency in `core/deps.py`
- JWT payload extended with `tenant_id`

**Design for extensibility NOW:**
- Keep `core/deps.py` clean so `get_tenant` can be added alongside `get_current_user`
- Structure JWT creation to easily add claims (tenant_id, role_id in later stories)
- Make AuditService accept `tenant_id` as an optional parameter (it will become required after Story 1.2)
- The `models/base.py` file should exist even if minimal — Story 1.2 will add TenantModel here

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Starter Template Evaluation] — Template selection rationale and provided features
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Auth, RBAC flow, rate limiting, audit logging decisions
- [Source: _bmad-output/planning-artifacts/architecture.md#Implementation Patterns & Consistency Rules] — Naming conventions, API format, error responses
- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries] — Complete directory structure and module organization
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.1] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/prd.md#Authentication & Access Control] — FR1-FR6 requirements
- [Source: _bmad-output/planning-artifacts/prd.md#Non-Functional Requirements] — NFR6 (TLS), NFR9 (bcrypt), NFR10 (rate limiting), NFR13 (audit logging)
- Starter Template Repository: https://github.com/fastapi/full-stack-fastapi-template

## Dev Agent Record

### Agent Model Used

<!-- To be filled by dev agent -->

### Debug Log References

<!-- To be filled by dev agent -->

### Completion Notes List

- Story created by create-story workflow on 2026-02-08
- Ultimate context engine analysis completed — comprehensive developer guide created
- Source artifacts analyzed: epics.md, prd.md, architecture.md
- No previous story intelligence (this is Story 1.1 — first story in project)
- No git history (project not yet initialized)

### File List

<!-- To be populated by dev agent during implementation -->
