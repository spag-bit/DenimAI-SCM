# Story 1.4: Factory Hierarchy & Data Scoping

Status: ready-for-dev

## Story

As a **factory-level user**,
I want to **see only the data from my assigned factory**,
so that **I focus on my own factory's operations without confusion** (FR5).

As a **company-level user**,
I want to **see data across all factories in my organization**,
so that **I can oversee the entire operation** (FR6).

## Acceptance Criteria

### AC 1: Factory-Scoped User Data Filtering
**Given** a user assigned to a specific factory
**When** they query any data endpoint (inspections, samples, predictions, etc.)
**Then** results are filtered to only their assigned factory

### AC 2: Company-Level User Cross-Factory Access
**Given** a company-level user (Admin/Operations Manager)
**When** they query any data endpoint
**Then** results include data from all factories within their tenant

### AC 3: Factory List Visibility for Admins
**Given** a tenant with multiple factories
**When** an admin views the factory list
**Then** all factories within the tenant are displayed with their status

### AC 4: Factory Isolation at Query Layer
**Given** a factory-scoped user
**When** they attempt to access data from a different factory
**Then** the data is not returned (filtered out at query layer)

### AC 5: User-Factory Association
**Given** an admin or supervisor
**When** they create or edit a user
**Then** they can assign the user to one or more factories
**And** the assignment is tenant-scoped (factories from Tenant A cannot be assigned to Tenant B users)

### AC 6: Factory Table and Status Management
**Given** the factory management system
**When** factories are created or updated
**Then** each factory has an id, tenant_id, name, status, and created_at timestamp
**And** factory status can be ACTIVE, MAINTENANCE, or INACTIVE

## Tasks / Subtasks

- [ ] Task 1: Create Factory Model and Table (AC: 6)
  - [ ] 1.1 Create `backend/app/modules/factories/__init__.py` — factory module init
  - [ ] 1.2 Create `backend/app/modules/factories/models.py` — `Factory(TenantModel, table=True)` with `name`, `status`, `created_at` fields
  - [ ] 1.3 Create `backend/app/modules/factories/schemas.py` — `FactoryPublic`, `FactoryCreate`, `FactoryUpdate` schemas using `CamelModel`
  - [ ] 1.4 Update `backend/app/models/__init__.py` — re-export Factory model
  - [ ] 1.5 Create `backend/app/alembic/versions/XXX_add_factory_table.py` — Migration for factory table with unique constraint on `(tenant_id, name)`

- [ ] Task 2: Create User-Factory Association (AC: 5)
  - [ ] 2.1 Create association table `user_factory` (many-to-many: users can be assigned to multiple factories, factories can have multiple users)
  - [ ] 2.2 Add migration for `user_factory` table with FK to user.id and factory.id
  - [ ] 2.3 Update User model in `modules/users/models.py` — add `factories` relationship using SQLModel `Relationship`
  - [ ] 2.4 Update `UserPublic` schema — add `factoryIds: list[UUID]` field

- [ ] Task 3: Extend Dependency Chain for Factory Resolution (AC: 1, 2, 4)
  - [ ] 3.1 Update `backend/app/core/deps.py` — add `get_factory_ids()` dependency that:
    - Resolves user's role (from Story 1.3 RBAC)
    - If role is factory-scoped (QC Inspector, Color Lab Technician, Production Planner, Factory Supervisor) → return user's assigned factory IDs
    - If role is company-level (Admin, Operations Manager) → return None (indicates "all factories")
  - [ ] 3.2 Create `CurrentUserFactories` type alias for dependency injection
  - [ ] 3.3 Update TenantModel base class or create scoping utility to support optional factory filtering in queries

- [ ] Task 4: Create Factory Management Service and Routes (AC: 3, 5, 6)
  - [ ] 4.1 Create `backend/app/modules/factories/service.py` — `create_factory()`, `get_factory_by_id()`, `get_factories_by_tenant()`, `update_factory()`, `delete_factory()` CRUD functions
  - [ ] 4.2 Create `backend/app/modules/factories/routes.py` — factory CRUD endpoints (admin-only)
  - [ ] 4.3 `GET /api/v1/factories` — list all factories for current tenant (admin or superuser only)
  - [ ] 4.4 `POST /api/v1/factories` — create a new factory (admin only)
  - [ ] 4.5 `PUT /api/v1/factories/{id}` — update factory name/status (admin only)
  - [ ] 4.6 `DELETE /api/v1/factories/{id}` — soft delete factory (admin only, prevent deletion if users are assigned)
  - [ ] 4.7 Register factory routes in `backend/app/api/main.py`

- [ ] Task 5: Add User-Factory Assignment Endpoints (AC: 5)
  - [ ] 5.1 Add `PATCH /api/v1/users/{id}/factories` endpoint in `modules/users/routes.py` — assign factories to user (admin/supervisor only)
  - [ ] 5.2 Validate that all factories belong to the same tenant as the user
  - [ ] 5.3 Add audit logging for factory assignment changes

- [ ] Task 6: Create Default Factory on Tenant Creation (AC: 6)
  - [ ] 6.1 Update `backend/app/core/db.py` `init_db()` — create a default "Main Factory" for the default tenant
  - [ ] 6.2 Ensure factory seeding is idempotent (safe to run multiple times)

- [ ] Task 7: Update Database Initialization and Seed Data (AC: 6)
  - [ ] 7.1 Update migration to seed default factory for existing default tenant
  - [ ] 7.2 Assign existing superuser to the default factory

- [ ] Task 8: Write Tests (AC: 1-6)
  - [ ] 8.1 Create `backend/tests/modules/factories/__init__.py`
  - [ ] 8.2 Create `backend/tests/modules/factories/test_routes.py` — factory CRUD API tests:
    - `test_create_factory_returns_201`
    - `test_list_factories_returns_only_tenant_factories`
    - `test_update_factory_status`
    - `test_delete_factory_with_assigned_users_returns_400`
    - `test_non_admin_cannot_create_factory`
  - [ ] 8.3 Create `backend/tests/modules/factories/test_service.py` — factory service unit tests
  - [ ] 8.4 Create `backend/tests/modules/factories/test_scoping.py` — factory data scoping tests:
    - `test_factory_scoped_user_sees_only_assigned_factory_data`
    - `test_company_level_user_sees_all_factories_data`
    - `test_factory_scoped_user_cannot_access_other_factory_data`
    - `test_cross_tenant_factory_assignment_prevented`
  - [ ] 8.5 Update `backend/tests/conftest.py` — add factory fixtures (test_factory, user_with_factory_assignment)
  - [ ] 8.6 Verify all existing tests still pass after changes

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This story establishes factory-based data scoping used by ALL future domain module stories (Color Lab, QC, Delay Predictor). Every domain query will need factory scoping. Get the dependency chain right.**

**Factory Scoping Strategy (Architecture Mandate):**
- Factory scoping builds on top of Story 1.2 (multi-tenant isolation) and Story 1.3 (RBAC)
- Dependency chain: JWT → get_current_user() → get_tenant() + get_role() → get_factory_ids()
- Factory-scoped users (QC Inspector, Color Lab Technician, Production Planner, Factory Supervisor): queries filtered by tenant_id AND factory_id
- Company-level users (Admin, Operations Manager): queries filtered by tenant_id only (no factory filter)
- Factory filtering happens at the query layer - NEVER expose cross-factory data to factory-scoped users

**User-Factory Relationship:**
- Many-to-many relationship: a user can be assigned to multiple factories (e.g., a supervisor covering 2 factories)
- User-factory assignment is tenant-scoped - cannot assign factories from different tenants
- Most users will be assigned to a single factory, but the data model supports multiple assignments

**Factory Status Lifecycle:**
- Factory status: ACTIVE (default), MAINTENANCE (temporarily offline), INACTIVE (permanently closed)
- Future stories may use factory status to filter active production lines
- DO NOT prevent data queries from MAINTENANCE or INACTIVE factories - users should still be able to view historical data

**Company-Level vs Factory-Level Roles (from Story 1.3):**

| Role | Scope | Factory Filtering |
|------|-------|-------------------|
| QC Inspector | Factory-level | Filtered by assigned factory IDs |
| Color Lab Technician | Factory-level | Filtered by assigned factory IDs |
| Production Planner | Factory-level | Filtered by assigned factory IDs |
| Factory Supervisor | Factory-level | Filtered by assigned factory IDs |
| Admin / Operations Manager | Company-level | NO factory filter (sees all) |

**API Conventions (established in Stories 1.1/1.2/1.3 — DO NOT deviate):**
- All endpoints under `/api/v1/` prefix
- JSON response fields: **camelCase** (via Pydantic `alias_generator = to_camel` on `CamelModel`)
- Error responses: `{ "detail": "...", "code": "ERROR_CODE" }` via `AppHTTPException`

### Architecture Compliance

**Backend Organization — MUST follow this structure (extending from Stories 1.1/1.2/1.3):**
```
backend/app/
├── api/
│   ├── deps.py             # UPDATE: add get_factory_ids(), CurrentUserFactories
│   └── main.py             # UPDATE: register factory routes
├── core/
│   └── db.py               # UPDATE: init_db creates default factory
├── models/
│   ├── __init__.py         # UPDATE: re-export Factory
│   └── base.py             # EXISTING: TenantModel, CamelModel
├── modules/
│   ├── factories/          # NEW module
│   │   ├── __init__.py
│   │   ├── models.py       # Factory (TenantModel), UserFactory association
│   │   ├── schemas.py      # FactoryPublic, FactoryCreate, FactoryUpdate
│   │   ├── service.py      # CRUD, factory assignment
│   │   └── routes.py       # CRUD endpoints
│   └── users/
│       ├── models.py       # UPDATE: add factories relationship
│       ├── schemas.py      # UPDATE: add factoryIds to UserPublic
│       └── routes.py       # UPDATE: add PATCH /users/{id}/factories endpoint
└── services/
    └── audit.py            # EXISTING: use for factory assignment audit logging
```

**Factory Scoping Dependency Chain (extends Story 1.2/1.3 deps.py):**
```
HTTP Request with JWT
  → OAuth2PasswordBearer extracts token
    → get_token_payload() decodes JWT → TokenPayload
      → get_current_user() resolves User from DB
        → get_factory_ids(current_user: User) determines:
          1. Load user.role from DB (via Story 1.3 RBAC)
          2. Check if role is company-level (Admin, Operations Manager) → return None (all factories)
          3. Else role is factory-level → load user.factories relationship → return list[UUID] of factory IDs
        → Domain queries use: tenant_id filter + (optional) factory_ids filter
          - If factory_ids is None → no factory filter (company-level user)
          - If factory_ids is [UUID1, UUID2] → WHERE factory_id IN (UUID1, UUID2)
```

**Query Pattern for Future Domain Modules:**
```python
# Example: In modules/quality_control/service.py
def get_inspections(
    session: Session,
    tenant_id: UUID,
    factory_ids: list[UUID] | None,  # None means all factories
    ...
):
    query = select(Inspection).where(Inspection.tenant_id == tenant_id)

    # Factory scoping - only if user is factory-scoped
    if factory_ids is not None:
        query = query.where(Inspection.factory_id.in_(factory_ids))

    return session.exec(query).all()
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| SQLModel | 0.0.32+ | Factory and UserFactory models | Already installed. Use TenantModel base for Factory. |
| FastAPI | Latest stable | `get_factory_ids()` dependency | Already installed. Use `Depends()` pattern. |

**DO NOT install any new packages for this story. All dependencies are already available.**

### File Structure Requirements

**Files to CREATE (new):**
- `backend/app/modules/factories/__init__.py` — Factory module init
- `backend/app/modules/factories/models.py` — `Factory(TenantModel, table=True)`, `UserFactory` association table
- `backend/app/modules/factories/schemas.py` — `FactoryPublic`, `FactoryCreate`, `FactoryUpdate`
- `backend/app/modules/factories/service.py` — CRUD, factory assignment
- `backend/app/modules/factories/routes.py` — Factory CRUD endpoints
- `backend/app/alembic/versions/XXX_add_factory_table.py` — Migration for factory and user_factory tables
- `backend/tests/modules/factories/__init__.py` — Factory tests init
- `backend/tests/modules/factories/test_routes.py` — Factory API tests
- `backend/tests/modules/factories/test_service.py` — Factory service unit tests
- `backend/tests/modules/factories/test_scoping.py` — Factory scoping enforcement tests

**Files to MODIFY (from Stories 1.1/1.2/1.3):**
- `backend/app/api/deps.py` — Add `get_factory_ids()`, `CurrentUserFactories`
- `backend/app/api/main.py` — Register factory routes
- `backend/app/core/db.py` — Call factory seeding in `init_db()`
- `backend/app/models/__init__.py` — Re-export Factory
- `backend/app/modules/users/models.py` — Add `factories` Relationship
- `backend/app/modules/users/schemas.py` — Add `factoryIds` to `UserPublic`
- `backend/app/modules/users/routes.py` — Add `PATCH /users/{id}/factories` endpoint
- `backend/tests/conftest.py` — Add factory fixtures

**Factory Table Schema:**
```sql
CREATE TABLE factory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'MAINTENANCE', 'INACTIVE')),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_factory_tenant_name UNIQUE (tenant_id, name)
);
CREATE INDEX ix_factory_tenant_id ON factory(tenant_id);
```

**UserFactory Association Table Schema (Many-to-Many):**
```sql
CREATE TABLE user_factory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    factory_id UUID NOT NULL REFERENCES factory(id) ON DELETE CASCADE,
    assigned_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_factory UNIQUE (user_id, factory_id)
);
CREATE INDEX ix_user_factory_user_id ON user_factory(user_id);
CREATE INDEX ix_user_factory_factory_id ON user_factory(factory_id);
```

**SQLModel Models Pattern:**
```python
# backend/app/modules/factories/models.py
from sqlmodel import Field, Relationship, SQLModel
from backend.app.models.base import TenantModel
from datetime import datetime
import uuid

class Factory(TenantModel, table=True):
    __tablename__ = "factory"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=200)
    status: str = Field(default="ACTIVE", max_length=20)  # ACTIVE, MAINTENANCE, INACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    users: list["User"] = Relationship(back_populates="factories", link_model=UserFactory)

class UserFactory(SQLModel, table=True):
    __tablename__ = "user_factory"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id")
    factory_id: uuid.UUID = Field(foreign_key="factory.id")
    assigned_at: datetime = Field(default_factory=datetime.utcnow)
```

**User Model Update:**
```python
# backend/app/modules/users/models.py
# ADD to existing User model:
factories: list["Factory"] = Relationship(back_populates="users", link_model=UserFactory)
```

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/modules/factories/test_routes.py` — Factory CRUD API tests:
  - `test_create_factory_returns_201`
  - `test_list_factories_returns_only_tenant_factories`
  - `test_update_factory_status`
  - `test_delete_factory_with_assigned_users_returns_400`
  - `test_non_admin_cannot_create_factory`
  - `test_cross_tenant_factory_access_denied`
- `tests/modules/factories/test_service.py` — Service unit tests:
  - `test_create_factory`
  - `test_get_factories_by_tenant`
  - `test_assign_user_to_factory`
  - `test_assign_user_to_multiple_factories`
- `tests/modules/factories/test_scoping.py` — Core scoping enforcement:
  - `test_factory_scoped_user_queries_filtered_by_assigned_factories`
  - `test_company_level_user_sees_all_factories`
  - `test_user_with_no_factory_assignment_gets_empty_results`
  - `test_cross_factory_data_access_prevented`
  - `test_get_factory_ids_returns_none_for_company_level_roles`
  - `test_get_factory_ids_returns_list_for_factory_level_roles`
- `tests/conftest.py` — Updated fixtures:
  - `test_factory` fixture: creates factory for test tenant
  - `test_user_with_factory` fixture: creates user assigned to test factory
  - `factory_scoped_user_headers` fixture: auth headers for factory-scoped user

**Test Coverage Targets:**
- Factory CRUD: all endpoints with admin and non-admin users
- Factory scoping: verify filtering works correctly for all role types
- Cross-tenant isolation: factory assignment scoped to tenant
- Edge cases: user with no factory assignment, user with multiple factories
- All existing tests must continue to pass (95+ tests from Stories 1.1, 1.2, 1.3)

### Previous Story Intelligence (Stories 1.1, 1.2 & 1.3)

**Key Learnings from Previous Stories:**

1. **TenantModel pattern (Story 1.2):** All domain models inherit from `TenantModel` base class which automatically includes `tenant_id` field and UUID primary key. Factory should follow this pattern.

2. **Dependency chain composability (Story 1.2 & 1.3):** Dependencies compose via `Depends()`. The chain is: `get_token_payload()` → `get_current_user()` → `get_tenant()` → `require_permission()`. Factory scoping adds `get_factory_ids()` to this chain.

3. **CamelModel for API schemas (Story 1.1):** All API schemas use `CamelModel` base which transforms snake_case Python fields to camelCase JSON. Factory schemas must follow this pattern.

4. **AppHTTPException for errors (Story 1.1/1.2/1.3):** Use `AppHTTPException(status_code, detail, code)` for structured error responses. Factory endpoints should use this for 400, 403, 404 errors.

5. **Relationship back_populates pattern (Story 1.2):** SQLModel relationships use `back_populates` for bidirectional associations. User ↔ Factory relationship via `UserFactory` link model follows this pattern.

6. **Module structure consistency (Story 1.3):** Every module has: `__init__.py`, `models.py`, `schemas.py`, `service.py`, `routes.py`. Factory module must follow this structure.

7. **Migration naming (Stories 1.1/1.2):** Alembic migrations use descriptive names like `add_rbac_tables.py`, `add_tenant_isolation.py`. Factory migration should be named `add_factory_hierarchy.py` or similar.

8. **Test organization (Story 1.1/1.2/1.3):** Tests mirror source structure: `tests/modules/{module_name}/test_routes.py`, `test_service.py`, etc. Factory tests follow this pattern.

9. **Audit logging for admin actions (Story 1.3):** User role assignment is audit-logged. Factory assignment should also be audit-logged for compliance.

10. **Superuser bypass pattern (Story 1.3):** Superusers bypass RBAC checks. Similarly, superusers should bypass factory scoping (see all factories).

11. **Nullable FK for backwards compatibility (Story 1.3):** When adding new FK to existing tables, make it nullable if existing records don't have values. User-factory is a separate association table, so this doesn't apply here.

12. **Idempotent seeding (Story 1.3):** Default role seeding is idempotent (safe to run multiple times). Factory seeding should also be idempotent.

13. **Default tenant UUID (Story 1.3):** `00000000-0000-0000-0000-000000000001` — seed default factory for this tenant.

14. **Test count baseline:** 95+ tests passing from Stories 1.1, 1.2, 1.3. All must continue passing after factory implementation.

### Git Intelligence

**Recent Commit Patterns (from git log):**
- `bc12e8d` — Story 1.2 completion (rebrand + multi-tenant isolation, 21 files, 589 insertions)
- Backend module structure consistently follows: `modules/{name}/routes.py`, `schemas.py`, `service.py`, `models.py`
- Tests mirror source: `tests/modules/{name}/`
- Alembic migrations in `backend/app/alembic/versions/`
- Frontend changes not required for backend-only stories (Story 1.4 is primarily backend)

**Code Patterns Established:**
- SQLModel for all DB models (not raw SQLAlchemy)
- Pydantic v2 patterns throughout (ConfigDict)
- `CamelModel` for API schemas, `SQLModel` for internal models
- `AppHTTPException` for structured errors
- `Depends()` chain in `deps.py` for cross-cutting concerns
- Relationship back_populates pattern for SQLModel relationships
- Association tables for many-to-many relationships (e.g., `UserFactory`)

### Future Story Awareness

**What Future Stories Will Depend on Factory Scoping:**

1. **Story 2.1 (Color Lab - Master Sample Upload):**
   - MasterSample model will have `factory_id` FK
   - Queries will filter by tenant_id + factory_ids (from this story)

2. **Story 3.1 (Quality Control - Defect Detection):**
   - Inspection model will have `factory_id` FK
   - Factory-scoped QC inspectors only see inspections from their factory

3. **Story 4.1 (Delay Predictor):**
   - DelayPrediction model will have `factory_id` FK
   - Production planners see predictions for their assigned factories

4. **Story 5.1-5.4 (Dashboard):**
   - Dashboard aggregations will respect factory scoping
   - Company-level users see cross-factory metrics, factory-scoped users see only their factory

5. **Story 6.1-6.3 (Alerts):**
   - Alert model will have `factory_id` FK
   - Alerts are factory-scoped and tenant-scoped

**Design for Extensibility NOW:**
- `get_factory_ids()` should return `list[UUID] | None` (None = all factories for company-level users)
- Factory scoping should be optional in domain queries - easily composable via `if factory_ids is not None` check
- DO NOT hard-code factory logic in TenantModel - keep it as a separate concern in deps.py
- Factory scoping composes AFTER tenant scoping and RBAC - maintain clear separation of concerns

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.4] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture] — Factory hierarchy design, user-factory association
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Factory data scoping strategy, dependency chain
- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries] — Module structure, file organization
- [Source: _bmad-output/planning-artifacts/prd.md#Authentication & Access Control] — FR5 (factory-scoped data), FR6 (company-level cross-factory access)
- [Source: _bmad-output/planning-artifacts/prd.md#SaaS B2B Platform Requirements] — Tenant model, factory hierarchy, RBAC matrix
- [Source: _bmad-output/implementation-artifacts/1-3-role-based-module-access-control.md] — RBAC dependency chain, role definitions, company-level vs factory-level roles

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

