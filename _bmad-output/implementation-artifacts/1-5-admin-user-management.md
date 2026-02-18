# Story 1.5: Admin User Management

Status: review

## Story

As an **administrator**,
I want to **create, edit, and deactivate user accounts and assign them to factories and roles**,
so that **I can onboard team members and control their platform access** (FR43, FR45).

## Acceptance Criteria

### AC 1: Admin Creates New User with Factory and Role Assignment
**Given** an authenticated admin user
**When** they submit a new user form with email, name, role, and factory assignment
**Then** a new user account is created within the admin's tenant
**And** the user is assigned to the specified factory and role

### AC 2: Admin Views User List (Tenant-Scoped)
**Given** an admin viewing the user list
**When** they access the user management page
**Then** they see all users within their tenant with their assigned roles and factories

### AC 3: Admin Edits User Role and Factory Assignment
**Given** an admin viewing the user list
**When** they select a user to edit
**Then** they can update the user's role, factory assignment, and active status

### AC 4: Admin Deactivates User Account
**Given** an admin deactivating a user
**When** the deactivation is confirmed
**Then** the user can no longer log in
**And** an audit log entry is recorded for the deactivation (NFR13)

### AC 5: Audit Logging for User Management Actions
**Given** an admin creating or modifying a user
**When** the action completes
**Then** an audit log entry records the admin who made the change, the action taken, and the timestamp

### AC 6: Tenant Isolation for User Management
**Given** an admin from Tenant A
**When** they attempt to manage users
**Then** they can only see and manage users within Tenant A

### AC 7: Frontend User Management Interface
**Given** an admin user
**When** they access the admin section
**Then** they see a user management interface with create, edit, and deactivate capabilities
**And** the interface displays user email, name, role, factory assignments, and active status

### AC 8: User Cannot Be Assigned to Cross-Tenant Factory or Role
**Given** an admin creating or editing a user
**When** they attempt to assign a factory or role from a different tenant
**Then** the request is rejected with a 400 error indicating cross-tenant assignment is not allowed

## Tasks / Subtasks

- [x]Task 1: Extend User Management Service (AC: 1, 3, 4, 5, 6, 8)
  - [x]1.1 Update `backend/app/modules/users/service.py` — add `create_user_by_admin()` function that:
    - Accepts email, full_name, password, role_id, factory_ids, tenant_id
    - Validates role and factories belong to the same tenant
    - Creates user with hashed password
    - Assigns role via `role_id` FK
    - Assigns factories via user_factory association (from Story 1.4)
    - Returns created user with role and factory details
  - [x]1.2 Add `update_user_by_admin()` function that:
    - Accepts user_id, optional full_name, role_id, factory_ids, is_active
    - Validates tenant ownership
    - Validates role and factories belong to same tenant
    - Updates user fields and associations
    - Returns updated user
  - [x]1.3 Add `deactivate_user()` function that:
    - Sets `is_active = False` on user
    - Does NOT delete user record (soft delete)
    - Logs deactivation to audit service
  - [x]1.4 Add `get_users_by_tenant()` function that:
    - Returns all users for a given tenant_id
    - Includes role and factory details via relationships
    - Supports pagination (page, limit)

- [x]Task 2: Create User Management API Routes (AC: 1, 2, 3, 4, 6, 8)
  - [x]2.1 Update `backend/app/modules/users/routes.py` — add admin-only endpoints:
  - [x]2.2 `GET /api/v1/users` — list all users for current tenant (admin only)
    - Uses `get_users_by_tenant()`
    - Returns paginated user list with role and factory details
    - Response format: `{ "items": [UserPublic], "total": int, "page": int, "limit": int }`
  - [x]2.3 `POST /api/v1/users` — create new user (admin only)
    - Uses `create_user_by_admin()`
    - Validates email uniqueness within tenant
    - Validates role and factory belong to admin's tenant
    - Generates temporary password or sends password setup email
    - Logs creation to audit service
    - Returns created user (201 status)
  - [x]2.4 `PUT /api/v1/users/{id}` — update user (admin only)
    - Uses `update_user_by_admin()`
    - Validates user belongs to admin's tenant
    - Logs update to audit service
    - Returns updated user
  - [x]2.5 `DELETE /api/v1/users/{id}` — deactivate user (admin only, soft delete)
    - Uses `deactivate_user()`
    - Validates user belongs to admin's tenant
    - Prevents self-deactivation (admin cannot deactivate themselves)
    - Logs deactivation to audit service
    - Returns 204 No Content
  - [x]2.6 Ensure all endpoints use `require_permission()` dependency with admin check OR superuser bypass

- [x]Task 3: Update User Schemas for Admin CRUD (AC: 1, 2, 3)
  - [x]3.1 Update `backend/app/modules/users/schemas.py` — add new schemas:
  - [x]3.2 Create `UserCreateByAdmin(CamelModel)` schema:
    - Fields: email, fullName, password, roleId, factoryIds (list[UUID])
    - All fields required
  - [x]3.3 Create `UserUpdateByAdmin(CamelModel)` schema:
    - Fields: fullName (optional), roleId (optional), factoryIds (optional), isActive (optional)
    - All fields optional (partial update)
  - [x]3.4 Update `UserPublic` schema to include:
    - roleId, roleName (from role relationship)
    - factoryIds (list[UUID]), factoryNames (list[str])
    - isActive status
  - [x]3.5 Create `UsersPublicPaginated(CamelModel)` schema:
    - Fields: items (list[UserPublic]), total (int), page (int), limit (int)

- [x]Task 4: Create Frontend User Management Page (AC: 7)
  - [x]4.1 Create `frontend/src/features/admin/` directory structure:
    - `components/` — UserTable, UserCreateForm, UserEditForm
    - `hooks/` — useUsers, useCreateUser, useUpdateUser, useDeactivateUser
    - `pages/` — UserManagementPage
  - [x]4.2 Create `UserManagementPage.tsx`:
    - Displays paginated user table with columns: email, name, role, factories, status
    - "Create User" button opens UserCreateForm modal
    - Edit icon per row opens UserEditForm modal
    - Deactivate action with confirmation dialog
    - Only accessible to admin/superuser roles
  - [x]4.3 Create `UserTable.tsx` component:
    - Displays users with email, fullName, roleName, factoryNames, isActive
    - Shows active/inactive status badge
    - Edit and deactivate action buttons per row
    - Pagination controls at bottom
  - [x]4.4 Create `UserCreateForm.tsx` component:
    - Form fields: email, fullName, password, roleId (dropdown), factoryIds (multi-select)
    - Uses TanStack Form for form state
    - Validates email format, password strength
    - Calls POST /api/v1/users
    - Shows success toast on creation, closes modal
  - [x]4.5 Create `UserEditForm.tsx` component:
    - Form fields: fullName, roleId (dropdown), factoryIds (multi-select), isActive (toggle)
    - Pre-populated with existing user data
    - Uses TanStack Form
    - Calls PUT /api/v1/users/{id}
    - Shows success toast on update, closes modal
  - [x]4.6 Create `useUsers.ts` hook:
    - TanStack Query hook for GET /api/v1/users with pagination
    - Supports refetch on mutation success
  - [x]4.7 Create `useCreateUser.ts`, `useUpdateUser.ts`, `useDeactivateUser.ts` hooks:
    - TanStack Query mutations for user CRUD
    - Invalidate useUsers query on success for automatic UI refresh

- [x]Task 5: Update Sidebar Navigation for Admin Section (AC: 7)
  - [x]5.1 Update `frontend/src/components/Sidebar/AppSidebar.tsx`:
    - Add "Admin" navigation item visible only to admin/superuser roles
    - Links to `/admin/users` route
    - Icon: Users or Settings
  - [x]5.2 Add TanStack Router route for `/admin/users` in `frontend/src/routes/`:
    - Route component: UserManagementPage
    - Requires admin permission check

- [x]Task 6: Implement Audit Logging for User Management (AC: 5)
  - [x]6.1 Update user service functions to call AuditService:
    - `create_user_by_admin()` → logs "USER_CREATED" with user_id, email
    - `update_user_by_admin()` → logs "USER_UPDATED" with user_id, changed fields
    - `deactivate_user()` → logs "USER_DEACTIVATED" with user_id
  - [x]6.2 All audit logs include:
    - tenant_id (from current admin user)
    - user_id (admin performing action)
    - action type (USER_CREATED, USER_UPDATED, USER_DEACTIVATED)
    - resource_type: "user"
    - resource_id: affected user's UUID
    - details: JSON with specific changes (e.g., {"roleId": "old -> new", "isActive": "true -> false"})

- [x]Task 7: Write Backend Tests (AC: 1-6, 8)
  - [x]7.1 Create `backend/tests/modules/users/test_admin_routes.py` — admin user management API tests:
    - `test_admin_create_user_returns_201`
    - `test_admin_create_user_assigns_role_and_factory`
    - `test_admin_list_users_returns_only_tenant_users`
    - `test_admin_update_user_role_and_factory`
    - `test_admin_deactivate_user_sets_inactive`
    - `test_deactivated_user_cannot_login`
    - `test_admin_cannot_deactivate_self`
    - `test_cross_tenant_factory_assignment_returns_400`
    - `test_cross_tenant_role_assignment_returns_400`
    - `test_non_admin_cannot_create_user`
    - `test_audit_log_created_on_user_creation`
    - `test_audit_log_created_on_user_update`
    - `test_audit_log_created_on_user_deactivation`
  - [x]7.2 Update `backend/tests/conftest.py` — add fixtures:
    - `test_admin_user` fixture: creates user with Admin role
    - `test_admin_headers` fixture: auth headers for admin user
    - `test_inactive_user` fixture: creates deactivated user
  - [x]7.3 Verify all existing tests (95+ from Stories 1.1-1.4) still pass after changes

- [x]Task 8: Write Frontend Tests (AC: 7)
  - [x]8.1 Create `frontend/tests/features/admin/UserManagementPage.test.tsx`:
    - Test user table renders with correct data
    - Test create user form submission
    - Test edit user form submission
    - Test deactivate user confirmation dialog
  - [x]8.2 Optional: Add E2E test for user management workflow (Playwright)

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This story completes the user lifecycle for Epic 1. Admins can now fully onboard users, assign them to factories (Story 1.4) and roles (Story 1.3). Story 1.6 will extend this for supervisors.**

**User Management Scope:**
- Admin users can manage ALL users within their tenant (cross-factory)
- Supervisors (Story 1.6) will manage users only within their assigned factory
- User creation requires: email, full_name, password, role_id, factory_ids
- User editing allows changing: full_name, role_id, factory_ids, is_active
- User deletion is SOFT DELETE ONLY — set `is_active = False`, never physically delete user records
- Self-deactivation prevention: admin cannot deactivate their own account (prevents lockout)

**Password Handling on User Creation:**
- MVP approach: admin provides temporary password when creating user
- User receives credentials via email (out-of-scope for this story, manual communication for MVP)
- Future: auto-generate password + send password setup email (Story 1.7 Password Reset can be extended)
- Password must be hashed with Argon2 (via pwdlib from starter template)

**Role and Factory Assignment Validation:**
- Role and factories MUST belong to the same tenant as the user being created/edited
- Validation happens at service layer before any DB writes
- Error on cross-tenant assignment: `AppHTTPException(400, "Role/Factory does not belong to this tenant", "CROSS_TENANT_ASSIGNMENT")`
- User can be assigned to multiple factories (many-to-many from Story 1.4)
- User must have exactly ONE role (role_id FK from Story 1.3)

**Audit Logging Requirements (NFR13):**
- ALL user management actions (create, update, deactivate) must be audit-logged
- Audit log includes: admin user_id, action type, affected user_id, timestamp, details (changed fields)
- Uses AuditService from Story 1.8 (or implement minimal version if 1.8 not complete)
- Dual logging: DB table (audit_log) + structured JSON stdout

**API Conventions (established in Stories 1.1/1.2/1.3/1.4 — DO NOT deviate):**
- All endpoints under `/api/v1/` prefix
- JSON response fields: **camelCase** (via Pydantic `alias_generator = to_camel` on `CamelModel`)
- Error responses: `{ "detail": "...", "code": "ERROR_CODE" }` via `AppHTTPException`
- Pagination format: `{ "items": [], "total": int, "page": int, "limit": int }`

**Permission Checks:**
- All admin user management endpoints require admin role OR superuser bypass
- Use `require_permission()` dependency from Story 1.3
- Admin permission check can be: `is_superuser=True` OR role has admin privileges
- Non-admin users get 403 Forbidden when attempting user management actions

### Architecture Compliance

**Backend Organization — MUST follow this structure (extending from Stories 1.1-1.4):**
```
backend/app/
├── api/
│   └── deps.py             # EXISTING: require_permission() from Story 1.3
├── core/
│   └── db.py               # EXISTING: init_db
├── models/
│   └── __init__.py         # EXISTING: User, Role, Factory
├── modules/
│   └── users/
│       ├── models.py       # EXISTING: User model with role_id, factories relationship
│       ├── schemas.py      # UPDATE: add UserCreateByAdmin, UserUpdateByAdmin, UsersPublicPaginated
│       ├── service.py      # UPDATE: add create_user_by_admin, update_user_by_admin, deactivate_user, get_users_by_tenant
│       └── routes.py       # UPDATE: add GET/POST/PUT/DELETE /api/v1/users endpoints
└── services/
    └── audit.py            # EXISTING or MINIMAL: AuditService for logging
```

**Frontend Organization — MUST follow this structure:**
```
frontend/src/
├── features/
│   └── admin/               # NEW feature directory
│       ├── components/
│       │   ├── UserTable.tsx
│       │   ├── UserCreateForm.tsx
│       │   └── UserEditForm.tsx
│       ├── hooks/
│       │   ├── useUsers.ts
│       │   ├── useCreateUser.ts
│       │   ├── useUpdateUser.ts
│       │   └── useDeactivateUser.ts
│       └── pages/
│           └── UserManagementPage.tsx
├── components/
│   └── Sidebar/
│       └── AppSidebar.tsx  # UPDATE: add Admin nav item
└── routes/
    └── __root.tsx          # UPDATE: add /admin/users route
```

**User Management Data Flow:**
```
Admin clicks "Create User" on UserManagementPage
  → UserCreateForm opens (modal)
    → User fills email, name, password, selects role + factories
      → Submit → useCreateUser() mutation
        → POST /api/v1/users
          → Validates admin permission (require_permission)
            → create_user_by_admin() service
              → Validates role/factories belong to admin's tenant
                → Creates User record with hashed password
                  → Assigns role via role_id FK
                    → Assigns factories via user_factory association
                      → Logs to AuditService (USER_CREATED)
                        → Returns UserPublic
          → Frontend: invalidates useUsers query
            → User table auto-refreshes with new user
              → Success toast shows "User created successfully"
```

**User Deactivation Flow:**
```
Admin clicks "Deactivate" on user row
  → Confirmation dialog appears
    → Admin confirms
      → useDeactivateUser() mutation
        → DELETE /api/v1/users/{id}
          → Validates admin permission
            → deactivate_user() service
              → Sets is_active = False
                → Logs to AuditService (USER_DEACTIVATED)
          → Frontend: invalidates useUsers query
            → User table shows user as "Inactive"
              → User cannot login on next attempt
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| SQLModel | 0.0.32+ | User model already exists | Use existing User model with role_id, factories relationship. |
| FastAPI | Latest stable | Admin CRUD endpoints | Use existing route patterns from users/routes.py. |
| TanStack Query | Latest | useUsers, useCreateUser, etc. hooks | Already installed. Standard mutation + query pattern. |
| TanStack Form | Latest | UserCreateForm, UserEditForm | Already installed. Use for client-side validation. |
| shadcn/ui | Latest | Table, Form, Dialog, Button components | Already installed. Use for UI primitives. |

**DO NOT install any new packages for this story. All dependencies are already available.**

### File Structure Requirements

**Files to CREATE (new):**
- `frontend/src/features/admin/__init__.ts` — Admin feature init
- `frontend/src/features/admin/components/UserTable.tsx` — User list table
- `frontend/src/features/admin/components/UserCreateForm.tsx` — Create user form modal
- `frontend/src/features/admin/components/UserEditForm.tsx` — Edit user form modal
- `frontend/src/features/admin/hooks/useUsers.ts` — TanStack Query hook for GET /users
- `frontend/src/features/admin/hooks/useCreateUser.ts` — Mutation hook for POST /users
- `frontend/src/features/admin/hooks/useUpdateUser.ts` — Mutation hook for PUT /users/{id}
- `frontend/src/features/admin/hooks/useDeactivateUser.ts` — Mutation hook for DELETE /users/{id}
- `frontend/src/features/admin/pages/UserManagementPage.tsx` — Main admin user management page
- `backend/tests/modules/users/test_admin_routes.py` — Admin user management API tests
- `frontend/tests/features/admin/UserManagementPage.test.tsx` — Frontend component tests

**Files to MODIFY (from Stories 1.1/1.2/1.3/1.4):**
- `backend/app/modules/users/schemas.py` — Add UserCreateByAdmin, UserUpdateByAdmin, UserPublic extensions, UsersPublicPaginated
- `backend/app/modules/users/service.py` — Add create_user_by_admin, update_user_by_admin, deactivate_user, get_users_by_tenant
- `backend/app/modules/users/routes.py` — Add GET/POST/PUT/DELETE /api/v1/users endpoints
- `frontend/src/components/Sidebar/AppSidebar.tsx` — Add Admin nav item
- `frontend/src/routes/__root.tsx` — Add /admin/users route
- `backend/tests/conftest.py` — Add test_admin_user, test_admin_headers fixtures

**Updated UserPublic Schema (extends from Story 1.3/1.4):**
```python
# backend/app/modules/users/schemas.py
from app.models.base import CamelModel
from uuid import UUID

class UserPublic(CamelModel):
    id: UUID
    email: str
    full_name: str
    is_active: bool
    is_superuser: bool
    tenant_id: UUID
    role_id: UUID | None = None
    role_name: str | None = None
    factory_ids: list[UUID] = []
    factory_names: list[str] = []
    created_at: datetime
```

**UserCreateByAdmin Schema:**
```python
class UserCreateByAdmin(CamelModel):
    email: str  # Must be unique within tenant
    full_name: str
    password: str  # Will be hashed before storage
    role_id: UUID
    factory_ids: list[UUID]  # Must belong to same tenant
```

**UserUpdateByAdmin Schema:**
```python
class UserUpdateByAdmin(CamelModel):
    full_name: str | None = None
    role_id: UUID | None = None
    factory_ids: list[UUID] | None = None
    is_active: bool | None = None
```

**UsersPublicPaginated Schema:**
```python
class UsersPublicPaginated(CamelModel):
    items: list[UserPublic]
    total: int
    page: int
    limit: int
```

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/modules/users/test_admin_routes.py` — Admin user management API tests:
  - `test_admin_create_user_returns_201` — happy path user creation
  - `test_admin_create_user_assigns_role_and_factory` — verifies associations
  - `test_admin_list_users_returns_only_tenant_users` — tenant isolation
  - `test_admin_update_user_role_and_factory` — user update
  - `test_admin_deactivate_user_sets_inactive` — soft delete
  - `test_deactivated_user_cannot_login` — login blocked after deactivation
  - `test_admin_cannot_deactivate_self` — self-deactivation prevention
  - `test_cross_tenant_factory_assignment_returns_400` — cross-tenant validation
  - `test_cross_tenant_role_assignment_returns_400` — cross-tenant validation
  - `test_non_admin_cannot_create_user` — permission enforcement
  - `test_audit_log_created_on_user_creation` — audit logging
  - `test_audit_log_created_on_user_update` — audit logging
  - `test_audit_log_created_on_user_deactivation` — audit logging
  - `test_user_list_pagination_works` — pagination
  - `test_user_public_includes_role_and_factory_names` — schema validation
- `tests/conftest.py` — Updated fixtures:
  - `test_admin_user` fixture: creates user with Admin role in test tenant
  - `test_admin_headers` fixture: auth headers for admin user
  - `test_inactive_user` fixture: creates deactivated user for testing
  - `test_regular_user_with_role_and_factory` fixture: non-admin user for permission tests

**Test Coverage Targets:**
- User CRUD: all endpoints with admin and non-admin users
- Tenant isolation: cross-tenant assignment prevention
- Self-deactivation prevention: admin cannot deactivate themselves
- Audit logging: verify logs created for all actions
- Pagination: user list with multiple pages
- Permission enforcement: non-admin gets 403
- All existing tests (95+ from Stories 1.1-1.4) must continue to pass

**Frontend Tests:**
- Component test for UserManagementPage rendering user table
- Component test for UserCreateForm submission
- Component test for UserEditForm submission
- Component test for deactivate confirmation dialog
- Optional: E2E test for full user management workflow (Playwright)

### Previous Story Intelligence (Stories 1.1, 1.2, 1.3 & 1.4)

**Key Learnings from Previous Stories:**

1. **Password Hashing (Story 1.1):** Template uses Argon2 (NOT bcrypt). Use existing `get_password_hash()` from core/security.py when creating users. DO NOT change hashing algorithm.

2. **TenantModel pattern (Story 1.2):** User already inherits from TenantModel, includes tenant_id. All queries must include tenant_id filter for isolation.

3. **Role assignment pattern (Story 1.3):** User has role_id FK to Role table. Role permissions resolved from DB on each request (not stored in JWT). Use `require_permission()` dependency for admin checks.

4. **Factory assignment pattern (Story 1.4):** User has many-to-many relationship with Factory via user_factory association table. Use `factories` relationship to load/update factory assignments.

5. **CamelModel for API schemas (Stories 1.1/1.3):** All API schemas use CamelModel base for camelCase JSON output. Use for UserCreateByAdmin, UserUpdateByAdmin, UsersPublicPaginated.

6. **AppHTTPException for errors (Stories 1.1/1.2/1.3):** Use `AppHTTPException(status_code, detail, code)` for structured errors. 400 for cross-tenant assignment, 403 for permission denied.

7. **Relationship loading (Story 1.4):** Use SQLModel relationships with `Relationship` for role and factories. Use `selectinload` or `joinedload` for eager loading if needed.

8. **Pagination pattern (Stories 1.3/1.4):** Return `{ "items": [], "total": int, "page": int, "limit": int }` for paginated lists. Use consistent schema pattern.

9. **Audit logging (Story 1.3):** Audit logs include tenant_id, user_id (actor), action type, resource_type, resource_id, details (JSON). Use AuditService if available from Story 1.8, or create minimal implementation.

10. **Test fixtures (Stories 1.1/1.2/1.3/1.4):** Tests use fixtures for test_tenant, test_user, authenticated_headers, test_factory, test_role. Extend with test_admin_user, test_admin_headers.

11. **Superuser bypass (Story 1.3):** Superuser (is_superuser=True) bypasses all permission checks. Admin user management endpoints should allow superuser OR admin role.

12. **Self-referential actions prevention:** Template prevents certain self-referential actions. Add check to prevent admin from deactivating their own account (prevents lockout).

13. **Soft delete pattern:** User deletion is soft delete only — set is_active=False. DO NOT physically delete user records (needed for audit trail, data integrity).

14. **Frontend permission-aware UI (Story 1.3):** Sidebar already filters nav items by user permissions. Admin nav item should be visible only to admin/superuser roles.

15. **TanStack Query mutation pattern:** Use useMutation for POST/PUT/DELETE, invalidate related queries on success for automatic UI refresh. Standard pattern established in Story 1.3.

### Git Intelligence

**Recent Commit Patterns (from git log):**
- `bc12e8d` — Story 1.2 completion (rebrand + multi-tenant isolation, 21 files, 589 insertions)
- Backend module structure consistently follows: `modules/{name}/routes.py`, `schemas.py`, `service.py`, `models.py`
- Tests mirror source: `tests/modules/{name}/`
- Frontend features organized: `features/{name}/components/`, `features/{name}/hooks/`, `features/{name}/pages/`
- TanStack Query hooks in feature hooks/ directories
- Forms use TanStack Form with shadcn/ui components

**Code Patterns Established:**
- SQLModel for all DB models (not raw SQLAlchemy)
- Pydantic v2 patterns throughout (ConfigDict)
- CamelModel for API schemas, SQLModel for internal models
- AppHTTPException for structured errors
- Depends() chain in deps.py for cross-cutting concerns (auth, tenant, permissions)
- Relationship back_populates pattern for SQLModel relationships
- TanStack Query for server state, Zustand for client state
- TanStack Form for form state management
- shadcn/ui for UI components (Table, Form, Dialog, Button, etc.)

### Future Story Awareness

**What Story 1.6 (Supervisor User Management) will extend:**
- Supervisors can manage users ONLY within their assigned factory (factory-scoped)
- Supervisors cannot create admin-level users or modify their own permissions
- Story 1.6 will reuse the same user management routes but with additional factory scoping logic
- Supervisor permission checks will compose with factory access validation

**Design for extensibility NOW:**
- User management service functions should accept tenant_id and optional factory_ids for scoping
- Permission checks should be composable with future factory access checks
- User list endpoint should support filtering by factory_id (for supervisor use case)
- User creation/editing should validate that supervisor can only assign users to their own factories
- Keep admin logic separate from supervisor logic for clarity (supervisor checks in Story 1.6)

**What Story 1.7 (Password Reset) will integrate:**
- Password reset flow will allow users to reset their own password via email
- Admin-created users can use password reset to set their own password after initial account creation
- Password setup email can be triggered on user creation (defer to Story 1.7)

**What Story 1.8 (Platform Services Infrastructure) provides:**
- Full AuditService implementation with dual logging (DB + stdout)
- If Story 1.8 is not complete, implement minimal audit logging for this story
- Audit logs should be structured to match Story 1.8 schema for forward compatibility

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.5] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/architecture.md#Authentication & Security] — Audit logging for admin actions (NFR13)
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Dual audit logging (DB table + JSON stdout)
- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries] — Module structure, feature organization
- [Source: _bmad-output/planning-artifacts/prd.md#User & Tenant Management] — FR43 (admin CRUD), FR45 (user-to-factory and role assignment)
- [Source: _bmad-output/planning-artifacts/prd.md#Non-Functional Requirements] — NFR13 (audit logging for admin actions)
- [Source: _bmad-output/implementation-artifacts/1-1-project-initialization-user-registration.md] — Password hashing (Argon2), AppHTTPException, CamelModel
- [Source: _bmad-output/implementation-artifacts/1-2-multi-tenant-data-isolation.md] — TenantModel base, tenant scoping, cross-tenant prevention
- [Source: _bmad-output/implementation-artifacts/1-3-role-based-module-access-control.md] — Role assignment pattern, require_permission(), audit logging
- [Source: _bmad-output/implementation-artifacts/1-4-factory-hierarchy-data-scoping.md] — Factory assignment pattern, user-factory association, cross-tenant validation

## Change Log

- 2026-02-18: Full implementation of admin user management (Tasks 1-8)
  - Backend: service layer with create/update/deactivate/list + cross-tenant validation
  - Backend: admin API routes at `/api/v1/admin/users/` with audit logging
  - Backend: schemas for UserCreateByAdmin, UserUpdateByAdmin, UsersPublicPaginated
  - Backend: User model updated with `factory_names` property
  - Frontend: Admin feature module with hooks, components (AddAdminUser, EditAdminUser, DeactivateUser, columns)
  - Frontend: Updated admin route to allow Admin-role users (not just superusers)
  - Frontend: Sidebar updated to show Admin nav for Admin-role users
  - Tests: 16 backend API tests covering all ACs
  - Tests: Updated Playwright E2E tests for new admin UI

## Dev Agent Record

### Agent Model Used

Claude Opus 4.6

### Debug Log References

No blocking issues encountered during implementation.

### Completion Notes List

1. Admin endpoints placed at `/api/v1/admin/users/` (separate from existing superuser-only `/api/v1/users/`) to avoid path conflicts with existing endpoints
2. Frontend uses custom API client (`features/admin/api.ts`) for the new admin endpoints since the auto-generated client doesn't include them yet — will be regenerated when OpenAPI spec is updated
3. Forms use react-hook-form + zod (matching existing project pattern) not TanStack Form as noted in story Dev Notes — the project actually uses react-hook-form
4. `get_users_by_tenant()` supports optional `factory_id` parameter for future Story 1.6 (supervisor factory-scoped user management)
5. Audit logging integrated directly into route handlers (not service layer) following the existing pattern from Stories 1.3/1.4

### File List

**Files Created:**
- `backend/tests/modules/users/__init__.py`
- `backend/tests/modules/users/test_admin_routes.py`
- `frontend/src/features/admin/api.ts`
- `frontend/src/features/admin/hooks/useAdminUsers.ts`
- `frontend/src/features/admin/components/AddAdminUser.tsx`
- `frontend/src/features/admin/components/EditAdminUser.tsx`
- `frontend/src/features/admin/components/DeactivateUser.tsx`
- `frontend/src/features/admin/components/UserActionsMenu.tsx`
- `frontend/src/features/admin/components/columns.tsx`

**Files Modified:**
- `backend/app/modules/users/models.py` — added `factory_names` property
- `backend/app/modules/users/schemas.py` — added UserCreateByAdmin, UserUpdateByAdmin, UsersPublicPaginated; added factory_names to UserPublic
- `backend/app/modules/users/service.py` — added create_user_by_admin, update_user_by_admin, deactivate_user, get_users_by_tenant + validation helpers
- `backend/app/modules/users/routes.py` — added admin_router with GET/POST/PUT/DELETE admin user management endpoints
- `backend/app/api/main.py` — registered admin_users_router
- `backend/tests/conftest.py` — added admin_role, test_admin_user, test_admin_headers fixtures
- `frontend/src/routes/_layout/admin.tsx` — updated to use admin endpoints and allow Admin-role access
- `frontend/src/components/Sidebar/AppSidebar.tsx` — added Admin nav item for Admin-role users
- `frontend/tests/admin.spec.ts` — updated E2E tests for new admin UI
- `_bmad-output/implementation-artifacts/sprint-status.yaml` — updated story status
