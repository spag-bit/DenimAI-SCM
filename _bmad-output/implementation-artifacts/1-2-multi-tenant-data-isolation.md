# Story 1.2: Multi-Tenant Data Isolation

Status: complete

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **platform operator**,
I want **each customer organization to have completely isolated data**,
so that **no tenant can access another tenant's information** (FR47, FR48).

## Acceptance Criteria

### AC 1: Tenant Context Derived from JWT
**Given** the platform has multiple tenants
**When** any authenticated API request is made
**Then** the tenant context is derived from the authenticated user's JWT `tenant_id` claim
**And** all database queries are automatically scoped by `tenant_id`

### AC 2: Cross-Tenant Access Prevention
**Given** a tenant with users and resources
**When** a user from a different tenant attempts to access those resources
**Then** the request returns 404 (resource not found) — never revealing cross-tenant data existence
**And** no error message or response body hints at the resource existing in another tenant

### AC 3: Automatic Tenant Assignment on Resource Creation
**Given** a new resource is created (any table)
**When** the record is persisted
**Then** the `tenant_id` is automatically set from the authenticated session
**And** the resource is only visible to users within that tenant

### AC 4: TenantModel Base Class Inheritance
**Given** the database schema
**When** a new domain model is created in any future story
**Then** it inherits from `TenantModel` base class which provides `tenant_id` column (FK to tenant), UUID primary key, and `created_at`/`updated_at` timestamps

### AC 5: Tenant Table and Default Tenant
**Given** the database
**When** the multi-tenant migration runs
**Then** a `tenant` table is created with `id` (UUID), `name`, `slug` (unique), `is_active`, `created_at`, `updated_at`
**And** a default tenant is created for existing users/data
**And** all existing User and Item records are backfilled with the default tenant_id

### AC 6: Superuser Cross-Tenant Access
**Given** a superuser (platform admin)
**When** they perform system-level operations
**Then** they can access resources across all tenants when needed
**And** the superuser bypass is explicit and auditable

### AC 7: User Registration with Tenant Context
**Given** a new user registering via the signup endpoint
**When** the registration completes
**Then** the user is assigned to the appropriate tenant (default tenant for MVP)
**And** subsequent login tokens include the correct `tenant_id` claim

## Tasks / Subtasks

- [x] Task 1: Create Tenant Model and TenantModel Base Class (AC: 4, 5)
  - [x]1.1 Refactor `backend/app/models/base.py` — add `UUIDMixin`, `TimestampMixin`, `TenantMixin`, `BaseModel`, and `TenantModel` data classes (all `table=False`)
  - [x]1.2 Create `backend/app/modules/tenants/__init__.py` — module init
  - [x]1.3 Create `backend/app/modules/tenants/models.py` — `Tenant(BaseModel, table=True)` with `name`, `slug` (unique), `is_active`, relationship to Users
  - [x]1.4 Create `backend/app/modules/tenants/schemas.py` — `TenantPublic`, `TenantCreate` schemas (CamelModel)
  - [x]1.5 Create `backend/app/modules/tenants/service.py` — `get_tenant_by_slug()`, `create_tenant()` CRUD functions

- [x] Task 2: Extend User Model with tenant_id (AC: 3, 5)
  - [x]2.1 Add `tenant_id: uuid.UUID` field to `User` model with FK to `tenant.id`, `index=True`
  - [x]2.2 Add `tenant: Tenant` relationship to User (back_populates="users")
  - [x]2.3 Update email uniqueness — change from global unique to unique within tenant (composite unique constraint `email + tenant_id`)
  - [x]2.4 Update `UserPublic` schema to include `tenantId` field

- [x] Task 3: Extend Item Model with tenant_id (AC: 3)
  - [x]3.1 Add `tenant_id: uuid.UUID` field to `Item` model in `models/__init__.py` with FK to `tenant.id`
  - [x]3.2 Add index on `item.tenant_id`

- [x] Task 4: Extend JWT Token with tenant_id Claim (AC: 1, 7)
  - [x]4.1 Update `create_access_token()` in `core/security.py` — add `tenant_id: str` parameter, include in JWT payload
  - [x]4.2 Update `create_refresh_token()` in `core/security.py` — add `tenant_id: str` parameter, include in JWT payload
  - [x]4.3 Update `TokenPayload` schema in `modules/auth/schemas.py` — add `tenant_id: str | None` field
  - [x]4.4 Update login route in `modules/auth/routes.py` — pass `user.tenant_id` to token creation
  - [x]4.5 Update refresh token route — pass `tenant_id` to new access token

- [x] Task 5: Create Tenant Resolution Dependencies (AC: 1, 2)
  - [x]5.1 Refactor `get_current_user()` in `api/deps.py` — extract token decoding into `get_token_payload()` dependency
  - [x]5.2 Create `get_current_tenant_id()` dependency — extract `tenant_id` from `TokenPayload`, return `uuid.UUID`
  - [x]5.3 Create `CurrentTenantId = Annotated[uuid.UUID, Depends(get_current_tenant_id)]` type alias
  - [x]5.4 Create `get_current_tenant()` dependency — resolve full Tenant object from DB (for when tenant details needed)
  - [x]5.5 Create `CurrentTenant = Annotated[Tenant, Depends(get_current_tenant)]` type alias

- [x] Task 6: Update CRUD Operations for Tenant Scoping (AC: 1, 2, 3)
  - [x]6.1 Update `create_user()` in `modules/users/service.py` — require `tenant_id`, set on User creation
  - [x]6.2 Update `get_user_by_email()` — add `tenant_id` filter to query
  - [x]6.3 Update user list endpoint (`GET /users/`) — filter by `tenant_id` for non-superuser; superuser sees all
  - [x]6.4 Update user detail endpoint (`GET /users/{id}`) — verify user belongs to same tenant, return 404 if not
  - [x]6.5 Update `create_item()` in `crud.py` — set `tenant_id` from authenticated context
  - [x]6.6 Update item list/detail endpoints — filter by `tenant_id`
  - [x]6.7 Update user registration (`POST /users/signup`) — assign default tenant for MVP

- [x] Task 7: Create Alembic Migration (AC: 5)
  - [x]7.1 Create migration file: create `tenant` table (id UUID PK, name, slug unique, is_active, created_at, updated_at)
  - [x]7.2 Insert default tenant record (`id='00000000-0000-0000-0000-000000000001'`, name='Default', slug='default')
  - [x]7.3 Add `tenant_id` column to `user` table — nullable first, backfill with default tenant, then alter to NOT NULL
  - [x]7.4 Add FK constraint `fk_user_tenant_id` from `user.tenant_id` to `tenant.id` with `ondelete=RESTRICT`
  - [x]7.5 Add index `ix_user_tenant_id` on `user.tenant_id`
  - [x]7.6 Add `tenant_id` column to `item` table — same nullable→backfill→NOT NULL pattern
  - [x]7.7 Add FK and index for `item.tenant_id`
  - [x]7.8 Add FK `fk_audit_log_tenant_id` from `audit_log.tenant_id` to `tenant.id` with `ondelete=SET NULL`

- [x] Task 8: Update Database Initialization (AC: 5, 7)
  - [x]8.1 Update `core/db.py` `init_db()` — create default tenant if not exists before creating superuser
  - [x]8.2 Assign the first superuser to the default tenant
  - [x]8.3 Register Tenant model import in `models/__init__.py` re-exports

- [x] Task 9: Write Tests (AC: 1-7)
  - [x]9.1 Update `tests/conftest.py` — add test tenant fixture, update user fixtures with tenant_id
  - [x]9.2 Write tenant isolation tests: user from tenant A cannot access tenant B resources (expect 404)
  - [x]9.3 Write tenant context tests: verify JWT contains tenant_id, verify dependency extraction
  - [x]9.4 Write tenant assignment tests: new user/item gets correct tenant_id automatically
  - [x]9.5 Write TenantModel base class tests: verify new models inheriting TenantModel get id, tenant_id, created_at, updated_at
  - [x]9.6 Write superuser bypass tests: superuser can access cross-tenant data where applicable
  - [x]9.7 Update existing auth tests — pass tenant context in token fixtures
  - [x]9.8 Update existing user/item tests — verify tenant scoping works
  - [x]9.9 Verify all existing 83 tests still pass after changes

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This is the multi-tenant foundation. The tenant_id scoping pattern established here propagates to EVERY future model and query in ALL 27 remaining stories. Get this right — a single query missing tenant_id is a data leak.**

**Multi-Tenant Strategy (Architecture Mandate):**
- Shared database with `tenant_id` column on ALL tables
- Query-level isolation — every SELECT, UPDATE, DELETE must include `WHERE tenant_id = :tid`
- JWT carries `tenant_id` claim — no DB lookup needed for tenant resolution on every request
- Return 404 (not 403) for cross-tenant access attempts — never reveal resource existence

**Password Hashing — CRITICAL DEVIATION FROM EPICS:**
- Story 1.1 discovered the template uses **Argon2** (not bcrypt as PRD assumed)
- Argon2 was kept as it's more secure — DO NOT change this
- `pwdlib` handles both Argon2 (primary) and bcrypt (fallback for migration)

**API Conventions (established in Story 1.1 — DO NOT deviate):**
- All endpoints under `/api/v1/` prefix
- JSON response fields: **camelCase** (via Pydantic `alias_generator = to_camel` on `CamelModel`)
- Error responses: `{ "detail": "...", "code": "ERROR_CODE", "field": "optional_field" }` via `AppHTTPException`
- Token schemas (Token, TokenPayload) use **snake_case** for OAuth2 RFC 6749 compliance — they inherit from SQLModel, NOT CamelModel

**Default Tenant Strategy (MVP):**
- A "Default" tenant (`id='00000000-0000-0000-0000-000000000001'`, slug='default') is created in migration
- All existing users are backfilled to this tenant
- New user registration assigns to default tenant (tenant selection/creation deferred to admin features in Story 1.5)
- Full tenant provisioning via admin UI is NOT in scope for this story

### Architecture Compliance

**Backend Organization — MUST follow this structure (extending from Story 1.1):**
```
backend/app/
├── core/
│   ├── config.py          # No changes needed
│   ├── db.py              # UPDATE: init_db creates default tenant
│   ├── deps.py            # UPDATE: add get_token_payload, get_current_tenant_id, CurrentTenantId
│   └── security.py        # UPDATE: add tenant_id to JWT creation functions
├── models/
│   ├── __init__.py        # UPDATE: re-export Tenant, TenantModel
│   └── base.py            # UPDATE: add UUIDMixin, TimestampMixin, TenantMixin, BaseModel, TenantModel
├── modules/
│   ├── auth/
│   │   ├── routes.py      # UPDATE: pass tenant_id to token creation
│   │   ├── schemas.py     # UPDATE: add tenant_id to TokenPayload
│   │   └── service.py     # UPDATE: authenticate with tenant context
│   ├── users/
│   │   ├── routes.py      # UPDATE: tenant-scoped queries
│   │   ├── models.py      # UPDATE: add tenant_id, tenant relationship
│   │   ├── schemas.py     # UPDATE: add tenantId to UserPublic
│   │   └── service.py     # UPDATE: add tenant_id to create/query functions
│   └── tenants/           # NEW module
│       ├── __init__.py
│       ├── models.py      # Tenant table model
│       ├── schemas.py     # TenantPublic, TenantCreate
│       └── service.py     # get_tenant_by_slug, create_tenant
└── services/
    └── audit.py           # Already has tenant_id — may need FK constraint only
```

**Data Flow for Tenant Resolution:**
```
HTTP Request with JWT
  → OAuth2PasswordBearer extracts token
    → get_token_payload() decodes JWT, returns TokenPayload
      → get_current_tenant_id() extracts tenant_id from payload
        → Route handler receives CurrentTenantId (uuid.UUID)
          → All queries include .where(Model.tenant_id == tenant_id)
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| SQLModel | 0.0.32 (latest) | ORM with TenantModel base | Template provides. Use mixin pattern (table=False base classes). Dropped Pydantic v1 support in 0.0.31. |
| Alembic | Latest stable | Multi-tenant migration | Template provides. Use nullable→backfill→NOT NULL pattern for adding FK columns to existing tables. |
| python-jose[cryptography] or PyJWT | Template version | JWT with tenant_id claim | Template provides. Add `tenant_id` field to JWT payload. |
| FastAPI | Latest stable | Dependency injection | Template provides. Chain: `oauth2 → get_token_payload → get_current_tenant_id`. |

**DO NOT install any new packages for this story. All dependencies are already in the template.**

### File Structure Requirements

**Files to CREATE (new):**
- `backend/app/modules/tenants/__init__.py` — Tenants module init
- `backend/app/modules/tenants/models.py` — `Tenant(BaseModel, table=True)` model
- `backend/app/modules/tenants/schemas.py` — `TenantPublic`, `TenantCreate`
- `backend/app/modules/tenants/service.py` — `get_tenant_by_slug()`, `create_tenant()`
- `backend/app/alembic/versions/b2c3d4e5f6a7_add_multi_tenancy.py` — Migration for tenant table, user/item tenant_id
- `backend/tests/modules/tenants/__init__.py` — Tenant test init
- `backend/tests/modules/tenants/test_isolation.py` — Cross-tenant isolation tests

**Files to MODIFY (from Story 1.1):**
- `backend/app/models/base.py` — Add `UUIDMixin`, `TimestampMixin`, `TenantMixin`, `BaseModel`, `TenantModel`
- `backend/app/models/__init__.py` — Re-export Tenant, TenantModel, BaseModel, new mixins
- `backend/app/core/security.py` — Add `tenant_id` parameter to `create_access_token()` and `create_refresh_token()`
- `backend/app/core/deps.py` — Add `get_token_payload()`, `get_current_tenant_id()`, `CurrentTenantId`, `get_current_tenant()`, `CurrentTenant`
- `backend/app/core/db.py` — Update `init_db()` to create default tenant, assign superuser to it
- `backend/app/modules/auth/schemas.py` — Add `tenant_id: str | None` to `TokenPayload`
- `backend/app/modules/auth/routes.py` — Pass `tenant_id` to token creation in login/refresh endpoints
- `backend/app/modules/users/models.py` — Add `tenant_id` field, `tenant` relationship
- `backend/app/modules/users/schemas.py` — Add `tenantId` to `UserPublic`
- `backend/app/modules/users/service.py` — Add `tenant_id` to `create_user()`, filter queries by tenant
- `backend/app/modules/users/routes.py` — Use `CurrentTenantId` in endpoints, tenant-scope queries
- `backend/tests/conftest.py` — Add test tenant fixture, update user/auth fixtures with tenant context

**Tenant Table Schema:**
```sql
CREATE TABLE tenant (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE UNIQUE INDEX ix_tenant_slug ON tenant(slug);
CREATE INDEX ix_tenant_name ON tenant(name);
```

**User Table Alterations:**
```sql
ALTER TABLE "user" ADD COLUMN tenant_id UUID;
UPDATE "user" SET tenant_id = '00000000-0000-0000-0000-000000000001' WHERE tenant_id IS NULL;
ALTER TABLE "user" ALTER COLUMN tenant_id SET NOT NULL;
ALTER TABLE "user" ADD CONSTRAINT fk_user_tenant_id FOREIGN KEY (tenant_id) REFERENCES tenant(id) ON DELETE RESTRICT;
CREATE INDEX ix_user_tenant_id ON "user"(tenant_id);
```

**Alembic Migration Pattern — CRITICAL:**
1. Create `tenant` table FIRST (referenced by FKs)
2. Insert default tenant record
3. Add `tenant_id` column as NULLABLE to existing tables
4. Backfill all existing rows with default tenant_id
5. ALTER column to NOT NULL
6. Add FK constraints and indexes
7. Do NOT use autogenerate — write migration manually to ensure correct order

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/conftest.py` — Update with test tenant fixture, update `get_superuser_token_headers()` to include tenant_id in JWT
- `tests/modules/tenants/test_isolation.py` — Core isolation tests:
  - `test_user_cannot_access_other_tenant_resources_returns_404`
  - `test_user_cannot_see_other_tenant_users`
  - `test_item_created_gets_correct_tenant_id`
  - `test_jwt_contains_tenant_id_claim`
  - `test_missing_tenant_id_in_token_returns_403`
  - `test_tenant_model_base_class_provides_required_fields`
- Update `tests/modules/auth/test_login.py` — Verify login response JWT includes tenant_id
- Update `tests/modules/auth/test_registration.py` — Verify registered user gets default tenant
- All 83 existing tests must continue to pass

**Test Coverage Targets:**
- Tenant isolation: 100% of cross-tenant scenarios
- JWT tenant context: token creation, extraction, validation
- CRUD with tenant scoping: create, read, list, update, delete
- Migration: verify backfill correctness

### Previous Story Intelligence (Story 1.1)

**Key Learnings from Story 1.1 Development:**
1. **Argon2 vs bcrypt:** Template uses Argon2 (not bcrypt). Keep Argon2 — DO NOT change.
2. **models/__init__.py vs models.py conflict:** Resolved by making `models/` a package with `__init__.py` as the re-export hub. `models.py` reduced to dead-code comment. Continue using `models/__init__.py` for re-exports.
3. **OAuth2 Token schema compliance:** `Token` and `TokenPayload` schemas must inherit from SQLModel (NOT CamelModel) to maintain snake_case for OAuth2 RFC 6749 compliance. When adding `tenant_id` to `TokenPayload`, keep it snake_case.
4. **CamelModel base:** Already configured in `models/base.py` with `alias_generator=to_camel` and `populate_by_name=True`.
5. **AppHTTPException:** Already exists in `core/exceptions.py` for structured error responses `{detail, code, field}`. Use this for tenant-related errors.
6. **AuditService already has tenant_id:** The `audit_log` table and `AuditService.log()` already accept `tenant_id` as an optional parameter. After this story, start passing tenant_id to audit calls.
7. **Test count:** 83 tests passing (60 template + 23 story). All must continue passing.
8. **Docker Compose issues:** Story 1.1 had 4 build/runtime issues resolved. Test in Docker after changes.
9. **Code review issues from 1.1:** Token type validation, rate limit error format, import ordering, dead-code cleanup — all resolved. Maintain these fixes.
10. **Thread safety:** Rate limiter uses `threading.Lock` — maintain this pattern for any shared in-memory state.

### Git Intelligence

**Commit History:**
- Single commit: `3580226 Initial commit: Full-Stack FastAPI Template`
- Story 1.1 changes are in working tree but uncommitted

**Patterns from Story 1.1 code:**
- Backend module structure: `modules/{name}/routes.py`, `schemas.py`, `service.py`, `models.py`
- Frontend feature structure: `features/{name}/components/`, `hooks/`, `pages/`
- Services in `services/` directory with static methods
- Test structure mirrors source: `tests/modules/{name}/`, `tests/services/`
- SQLModel used for all DB models — not raw SQLAlchemy
- Pydantic v2 patterns throughout (ConfigDict, not class Config)

### Future Story Awareness

**What Story 1.3 (Role-Based Module Access Control) will add:**
- Role table, Permission table, user-role association
- `require_permission()` FastAPI dependency in `core/deps.py`
- Frontend auth-aware sidebar filtering by user permissions

**Design for extensibility NOW:**
- The `get_token_payload()` refactor will make it easy for Story 1.3 to extract role claims from JWT
- The `CurrentTenantId` dependency pattern should be composable with a future `CurrentRole` dependency
- TenantModel base class must be stable — all future domain models (MasterSample, Inspection, DelayPrediction, Alert, etc.) will inherit from it
- Factory-scoped filtering (Story 1.4) will extend the dependency chain: `tenant_id → factory_ids` — design deps.py to accommodate this

**What Story 1.4 (Factory Hierarchy & Data Scoping) will add:**
- Factory table (tenant_id FK, name, status)
- User-factory association
- `factory_ids` resolution alongside `tenant_id`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture] — Multi-tenant strategy: shared DB with tenant_id, TenantModel base class
- [Source: _bmad-output/planning-artifacts/architecture.md#Authentication & Security] — JWT carries tenant_id, RBAC resolution from DB, audit logging
- [Source: _bmad-output/planning-artifacts/architecture.md#Implementation Patterns & Consistency Rules] — Naming conventions, camelCase API, module structure
- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries] — Complete directory structure, service boundaries, data flow
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Implementation sequence step 2: multi-tenant data model
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.2] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/prd.md#SaaS B2B Platform Requirements] — Tenant model: company-level multi-tenancy, data isolation, tenant-scoped resources
- [Source: _bmad-output/planning-artifacts/prd.md#Non-Functional Requirements] — NFR8 (tenant isolation at query layer), NFR12 (API validates tenant context), NFR14 (20 tenants × 5 factories)
- [Source: _bmad-output/implementation-artifacts/1-1-project-initialization-user-registration.md] — Previous story learnings, file list, code review findings
- [Source: SQLModel 0.0.32 Release Notes] — Latest stable version, mixin patterns, Pydantic v2 only
- [Source: SQLAlchemy 2.0 Session Events] — `do_orm_execute` event for automatic tenant filtering (optional defense-in-depth)

## Dev Agent Record

### Agent Model Used

Claude Opus 4.6 (claude-opus-4-6)

### Debug Log References

None — implementation was clean with one test fix required.

### Completion Notes List

- **C1**: All 9 tasks (45 subtasks) implemented and verified. 95 tests passing (83 baseline from Story 1.1 + 12 new multi-tenant isolation tests).
- **C2**: Tenant model uses `SQLModel` directly (not `BaseModel` base class) because Tenant is the root entity — it doesn't need `tenant_id` on itself. Future domain models (Factory, MasterSample, etc.) should inherit from `TenantModel`.
- **C3**: `Tenant.users` relationship uses `back_populates="tenant"` on User model. Item model does NOT have a relationship to Tenant (only the FK column) — this is intentional to keep Item lightweight.
- **C4**: Email uniqueness changed from global to per-tenant via `UniqueConstraint("email", "tenant_id", name="uq_user_email_tenant")`. The migration drops the old `ix_user_email` unique index and creates the composite constraint.
- **C5**: `get_user_by_email()` accepts optional `tenant_id` — when `None`, searches across all tenants (superuser use case). This was a deliberate design choice for backward compatibility.
- **C6**: `test_missing_tenant_id_in_token_returns_403` was fixed during validation — original test used a random UUID as subject (non-existent user), so `get_current_user` would return 404 before the tenant check. Fixed to create a real user so the dependency chain reaches `get_current_tenant_id()`.
- **C7**: Superuser endpoints (`GET /users/`) do NOT filter by tenant — they see all users across tenants. Non-superuser user detail (`GET /users/{id}`) returns 404 for cross-tenant access (never 403, per AC 2).
- **C8**: Item endpoints use dual isolation: `tenant_id` check first (404 if cross-tenant), then `owner_id` check (403 if not owner). Superuser bypasses both.
- **C9**: AuditService calls in user registration now pass `tenant_id` for proper audit scoping.
- **C10**: Default tenant ID is a well-known UUID constant: `00000000-0000-0000-0000-000000000001`. This is used in migration backfill, init_db, user registration, and test fixtures.

### Deferred
- **M1**: No admin API for tenant CRUD (create/list/update tenants) — deferred to Story 1.5 (Admin Panel).
- **M2**: No SQLAlchemy `do_orm_execute` event for automatic tenant filtering (defense-in-depth) — manual `.where()` clauses used instead. Could be added as future enhancement.

### File List

**Files CREATED (new):**
- `backend/app/modules/tenants/__init__.py`
- `backend/app/modules/tenants/models.py`
- `backend/app/modules/tenants/schemas.py`
- `backend/app/modules/tenants/service.py`
- `backend/app/alembic/versions/b2c3d4e5f6a7_add_multi_tenancy.py`
- `backend/tests/modules/tenants/__init__.py`
- `backend/tests/modules/tenants/test_isolation.py`

**Files MODIFIED:**
- `backend/app/models/base.py` — Added UUIDMixin, TimestampMixin, TenantMixin, BaseModel, TenantModel
- `backend/app/models/__init__.py` — Re-exports for Tenant, TenantModel, BaseModel, mixins; Item model updated with tenant_id
- `backend/app/core/security.py` — Added tenant_id parameter to create_access_token() and create_refresh_token()
- `backend/app/api/deps.py` — Added get_token_payload(), get_current_tenant_id(), CurrentTenantId, get_current_tenant(), CurrentTenant
- `backend/app/core/db.py` — init_db() creates default tenant before superuser
- `backend/app/modules/auth/schemas.py` — Added tenant_id to TokenPayload
- `backend/app/modules/auth/routes.py` — Pass tenant_id to token creation in login/refresh
- `backend/app/modules/users/models.py` — Added tenant_id FK, tenant relationship, composite unique constraint
- `backend/app/modules/users/schemas.py` — Added tenant_id to UserPublic
- `backend/app/modules/users/service.py` — create_user() requires tenant_id; get_user_by_email() has optional tenant_id filter
- `backend/app/modules/users/routes.py` — All endpoints use CurrentTenantId for tenant-scoped queries
- `backend/app/api/routes/items.py` — All endpoints use CurrentTenantId for tenant-scoped queries
- `backend/app/crud.py` — create_item() requires tenant_id
- `backend/tests/conftest.py` — Updated cleanup order, imports Tenant
- `backend/tests/utils/user.py` — create_random_user() and authentication_token_from_email() use default tenant
- `backend/tests/utils/item.py` — create_random_item() passes tenant_id from user
- `backend/tests/api/routes/test_users.py` — Updated with tenant-aware user creation and tenant isolation tests
- `backend/tests/api/routes/test_items.py` — Works with tenant-scoped item endpoints
- `backend/tests/crud/test_user.py` — All user CRUD tests use default tenant
