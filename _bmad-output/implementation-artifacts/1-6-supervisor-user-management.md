# Story 1.6: Supervisor User Management

Status: ready-for-dev

## Story

As a **factory supervisor**,
I want to **manage users within my assigned factory**,
so that **I can onboard and adjust my team without waiting for a company admin** (FR46).

## Acceptance Criteria

### AC 1: Supervisor Views Factory-Scoped User List
**Given** an authenticated supervisor user assigned to Factory A
**When** they access the user management page
**Then** they can only see users assigned to Factory A
**And** users from other factories are not visible in the list

### AC 2: Supervisor Creates User Scoped to Their Factory
**Given** a supervisor assigned to Factory A
**When** they create a new user
**Then** the user is automatically scoped to Factory A
**And** the supervisor cannot assign the user to a different factory

### AC 3: Supervisor Role Assignment Restrictions
**Given** a supervisor creating or editing a user
**When** they select a role for the user
**Then** they can only assign roles that are equal to or below their own permission level
**And** they cannot assign admin-level roles

### AC 4: Supervisor Cannot Manage Cross-Factory Users
**Given** a supervisor assigned to Factory A
**When** they attempt to view or edit a user from Factory B
**Then** the user is not visible in their user list
**And** direct access attempts return 404 or 403

### AC 5: Supervisor Cannot Modify Their Own Permissions
**Given** a supervisor user
**When** they attempt to edit their own user record
**Then** they cannot change their own role
**And** they cannot change their own factory assignment

### AC 6: Audit Logging for Supervisor Actions
**Given** a supervisor managing a user
**When** the action completes (create, update, deactivate)
**Then** an audit log entry is recorded
**And** the log identifies the supervisor as the actor

### AC 7: Supervisor Uses Same User Management Interface
**Given** a supervisor user
**When** they access the user management page
**Then** they see the same UserManagementPage component as admins
**And** the interface automatically filters users by their factory scope

### AC 8: Supervisor Cannot Create Superuser or Admin Accounts
**Given** a supervisor creating a user
**When** they attempt to assign a role with admin privileges
**Then** the role dropdown does not include admin-level roles
**And** API validation blocks any attempt to assign admin roles

## Tasks / Subtasks

- [ ] Task 1: Extend Authorization Middleware for Factory-Scoped Supervisor Checks (AC: 1, 2, 4, 8)
  - [ ] 1.1 Update `backend/app/api/deps.py` — add `require_supervisor_or_admin()` dependency that:
    - Returns current user with tenant_id, factory_ids, role, and permissions
    - Validates user has admin OR supervisor role
    - If supervisor: validates factory_ids is not empty (supervisors must have factory assignment)
    - Returns factory scope information for query filtering
  - [ ] 1.2 Add `get_supervisor_factory_scope()` dependency that:
    - Checks if current user is supervisor
    - Returns list of factory_ids the supervisor can manage
    - Returns None if user is admin (admin has cross-factory access)
    - Raises 403 if user is neither admin nor supervisor
  - [ ] 1.3 Add helper function `validate_user_in_supervisor_scope()` that:
    - Accepts target_user_id and supervisor_factory_scope
    - Queries User table to check if target user belongs to supervisor's factories
    - Returns True if in scope, False otherwise
    - Used before any user edit/deactivate operation by supervisors

- [ ] Task 2: Extend User Management Service for Factory-Scoped Operations (AC: 2, 3, 8)
  - [ ] 2.1 Update `backend/app/modules/users/service.py` — add `create_user_by_supervisor()` function that:
    - Accepts supervisor_user, email, full_name, password, role_id
    - Validates role_id is NOT an admin-level role
    - Validates role_id belongs to supervisor's tenant
    - Automatically sets factory_ids to supervisor's assigned factories (supervisor cannot choose factory)
    - Creates user with hashed password
    - Assigns role and factories
    - Returns created user
  - [ ] 2.2 Add `update_user_by_supervisor()` function that:
    - Accepts supervisor_user, target_user_id, optional full_name, role_id, is_active
    - Validates target user belongs to supervisor's factories via `validate_user_in_supervisor_scope()`
    - Validates role_id is NOT an admin-level role (if role_id provided)
    - Prevents supervisor from changing factory assignment (factory_ids field ignored)
    - Prevents self-editing of role or factory assignment
    - Updates allowed fields and returns updated user
  - [ ] 2.3 Add `deactivate_user_by_supervisor()` function that:
    - Accepts supervisor_user, target_user_id
    - Validates target user belongs to supervisor's factories
    - Prevents self-deactivation
    - Sets is_active = False
    - Logs deactivation to audit service
  - [ ] 2.4 Add `get_users_by_supervisor()` function that:
    - Accepts supervisor_user
    - Returns users filtered by supervisor's factory_ids
    - Includes role and factory details
    - Supports pagination

- [ ] Task 3: Extend User Management API Routes for Supervisor Access (AC: 1, 2, 3, 4, 5, 6, 8)
  - [ ] 3.1 Update `backend/app/modules/users/routes.py` — modify existing endpoints:
  - [ ] 3.2 `GET /api/v1/users` — extend to support both admin and supervisor:
    - Use `require_supervisor_or_admin()` dependency
    - If supervisor: call `get_users_by_supervisor()` with factory filtering
    - If admin: call `get_users_by_tenant()` (existing function from Story 1.5)
    - Returns factory-scoped user list for supervisors, tenant-wide list for admins
  - [ ] 3.3 `POST /api/v1/users` — extend to support both admin and supervisor:
    - Use `require_supervisor_or_admin()` dependency
    - If supervisor: call `create_user_by_supervisor()` (validates role restrictions, auto-assigns factory)
    - If admin: call `create_user_by_admin()` (existing function from Story 1.5)
    - Returns 403 if supervisor attempts to assign admin role (validated at service layer)
  - [ ] 3.4 `PUT /api/v1/users/{id}` — extend to support both admin and supervisor:
    - Use `require_supervisor_or_admin()` dependency
    - If supervisor: call `update_user_by_supervisor()` (validates scope, prevents factory/role escalation)
    - If admin: call `update_user_by_admin()` (existing function from Story 1.5)
    - Returns 404 if supervisor attempts to edit user outside their factory scope
    - Returns 403 if supervisor attempts to edit their own role or factory
  - [ ] 3.5 `DELETE /api/v1/users/{id}` — extend to support both admin and supervisor:
    - Use `require_supervisor_or_admin()` dependency
    - If supervisor: call `deactivate_user_by_supervisor()` (validates scope, prevents self-deactivation)
    - If admin: call `deactivate_user()` (existing function from Story 1.5)
    - Returns 404 if supervisor attempts to deactivate user outside their factory scope
  - [ ] 3.6 Add validation helper in routes that:
    - Checks if current user is supervisor attempting to assign admin role
    - Returns structured error: `AppHTTPException(403, "Supervisors cannot assign admin-level roles", "PERMISSION_DENIED")`

- [ ] Task 4: Extend Frontend User Management for Supervisor Role (AC: 7, 8)
  - [ ] 4.1 Update `frontend/src/features/admin/hooks/useUsers.ts`:
    - No changes needed — hook already calls GET /api/v1/users which auto-filters by user role
  - [ ] 4.2 Update `frontend/src/features/admin/components/UserCreateForm.tsx`:
    - Add logic to fetch current user's role from auth context
    - If current user is supervisor:
      - Hide factory selection dropdown (factory auto-assigned by backend)
      - Filter role dropdown to exclude admin-level roles
      - Display info message: "New users will be assigned to your factory automatically"
    - If current user is admin:
      - Show factory selection dropdown (existing behavior from Story 1.5)
      - Show all role options (existing behavior)
  - [ ] 4.3 Update `frontend/src/features/admin/components/UserEditForm.tsx`:
    - Add logic to fetch current user's role and ID from auth context
    - If current user is supervisor:
      - Disable factory selection field (display only, cannot change)
      - Filter role dropdown to exclude admin-level roles
      - If editing self: disable role and factory fields entirely
      - Display info message: "You cannot change factory assignments or assign admin roles"
    - If current user is admin:
      - Enable all fields (existing behavior from Story 1.5)
  - [ ] 4.4 Update `frontend/src/features/admin/pages/UserManagementPage.tsx`:
    - No changes needed — page already displays filtered user list from backend
    - Optionally: add factory badge to user table for supervisors to show which factory users belong to

- [ ] Task 5: Add Role-Level Permission Configuration (AC: 3, 8)
  - [ ] 5.1 Update `backend/app/modules/users/models.py` — extend Role model:
    - Add `is_admin_role` boolean field (default False)
    - Admin and Operations Manager roles have `is_admin_role = True`
    - All other roles (QC Inspector, Color Lab Tech, Production Planner, Supervisor) have `is_admin_role = False`
  - [ ] 5.2 Create migration file for Role table update:
    - `alembic revision -m "add_is_admin_role_to_role_table"`
    - Migration sets `is_admin_role = True` for existing admin roles
  - [ ] 5.3 Update `backend/app/modules/users/service.py`:
    - Add `get_assignable_roles_for_supervisor()` function that:
      - Returns roles where `is_admin_role = False` for given tenant
      - Used by supervisor create/edit flows to filter role options
    - Add `is_role_admin_level()` function that:
      - Checks if given role_id has `is_admin_role = True`
      - Used for validation in supervisor flows

- [ ] Task 6: Update Sidebar Navigation Permissions (AC: 7)
  - [ ] 6.1 Update `frontend/src/components/Sidebar/AppSidebar.tsx`:
    - Admin nav item should be visible to users with admin OR supervisor roles
    - Check user.role in auth context to determine visibility
    - Both admin and supervisor navigate to `/admin/users` route

- [ ] Task 7: Write Backend Tests for Supervisor User Management (AC: 1-8)
  - [ ] 7.1 Create `backend/tests/modules/users/test_supervisor_routes.py` — supervisor-specific tests:
    - `test_supervisor_list_users_returns_only_factory_users` — validates factory scoping
    - `test_supervisor_cannot_see_users_from_other_factory` — cross-factory isolation
    - `test_supervisor_create_user_auto_assigns_supervisor_factory` — auto-factory assignment
    - `test_supervisor_cannot_assign_admin_role` — role restriction enforcement
    - `test_supervisor_cannot_assign_user_to_different_factory` — factory assignment restriction
    - `test_supervisor_cannot_edit_user_from_other_factory` — cross-factory edit prevention
    - `test_supervisor_cannot_edit_own_role` — self-editing prevention
    - `test_supervisor_cannot_edit_own_factory` — self-editing prevention
    - `test_supervisor_cannot_deactivate_self` — self-deactivation prevention
    - `test_supervisor_deactivate_user_in_scope` — happy path deactivation
    - `test_supervisor_actions_logged_to_audit` — audit logging verification
    - `test_admin_can_still_manage_all_users` — admin permissions unchanged
  - [ ] 7.2 Update `backend/tests/conftest.py` — add fixtures:
    - `test_supervisor_user` fixture: creates user with Supervisor role assigned to test_factory
    - `test_supervisor_headers` fixture: auth headers for supervisor user
    - `test_factory_b` fixture: second factory in same tenant for cross-factory tests
    - `test_user_in_factory_b` fixture: user assigned to factory_b for isolation tests
  - [ ] 7.3 Verify all existing tests from Stories 1.1-1.5 still pass

- [ ] Task 8: Write Frontend Tests (AC: 7, 8)
  - [ ] 8.1 Create `frontend/tests/features/admin/SupervisorUserManagement.test.tsx`:
    - Test supervisor sees factory-scoped user list
    - Test supervisor create form hides factory selector
    - Test supervisor create form filters admin roles
    - Test supervisor edit form disables factory field
    - Test supervisor edit form filters admin roles
  - [ ] 8.2 Update existing `frontend/tests/features/admin/UserManagementPage.test.tsx`:
    - Add test cases for supervisor role context
    - Verify role-based UI changes

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: Story 1.6 extends Story 1.5 (Admin User Management) with factory-scoped authorization for supervisors. Supervisors and admins use the SAME routes and UI components, but with different authorization and filtering logic.**

**Key Design Principle: Authorization, Not New Routes**
- DO NOT create separate supervisor-specific routes (e.g., `/api/v1/supervisor/users`)
- Use the existing `/api/v1/users` routes from Story 1.5
- Add authorization checks that branch on current user's role (admin vs supervisor)
- Supervisors use the same UserManagementPage frontend component with role-based UI adjustments

**Supervisor Capabilities vs Restrictions:**

| Capability | Supervisor | Admin |
|---|---|---|
| View users | Only users in their assigned factory | All users in tenant |
| Create user | Yes, auto-assigned to supervisor's factory | Yes, can assign to any factory |
| Assign factory | No (auto-assigned) | Yes (manual selection) |
| Assign role | Only non-admin roles | All roles including admin |
| Edit user | Only users in their factory | All users in tenant |
| Deactivate user | Only users in their factory | All users in tenant |
| Edit own role | No | Yes (if not self) |
| Edit own factory | No | Yes (if not self) |

**Factory Scoping Logic:**
- Supervisor has `factory_ids` list from their user record (from Story 1.4)
- All user queries for supervisor are filtered by `factory_id IN supervisor.factory_ids`
- Supervisor creating user: backend automatically sets `factory_ids = supervisor.factory_ids`
- Supervisor editing user: backend validates `target_user.factory_ids` overlaps with `supervisor.factory_ids`
- Admin has no factory filter applied (cross-factory access)

**Role Assignment Restrictions:**
- Add `is_admin_role` boolean field to Role model
- Roles with admin privileges (Admin, Operations Manager): `is_admin_role = True`
- Roles without admin privileges (QC Inspector, Color Lab Tech, Production Planner, Supervisor): `is_admin_role = False`
- Supervisor can only assign roles where `is_admin_role = False`
- Backend validation: if supervisor attempts to assign role with `is_admin_role = True`, return 403 with code `PERMISSION_DENIED`
- Frontend validation: filter role dropdown to exclude admin roles when current user is supervisor

**Self-Editing Prevention:**
- Supervisor cannot change their own role (prevents privilege escalation)
- Supervisor cannot change their own factory assignment (prevents scope expansion)
- Backend service layer checks: if `target_user_id == current_user_id` and role/factory is being changed, return 403
- This applies to supervisors only — admins can edit their own details (inherited from Story 1.5 behavior)

**Audit Logging Requirements:**
- ALL supervisor actions (create, update, deactivate) must be audit-logged
- Audit log includes: supervisor's user_id, action type, affected user_id, timestamp, details
- Use same AuditService from Story 1.5/1.8
- Audit entries should clearly identify supervisor vs admin as actor for accountability

### Architecture Compliance

**Backend Organization — Extending Story 1.5 files:**
```
backend/app/
├── api/
│   └── deps.py                 # UPDATE: add require_supervisor_or_admin(), get_supervisor_factory_scope()
├── modules/
│   └── users/
│       ├── models.py           # UPDATE: add is_admin_role to Role model
│       ├── schemas.py          # NO CHANGES (reuse existing schemas from Story 1.5)
│       ├── service.py          # UPDATE: add create_user_by_supervisor, update_user_by_supervisor, deactivate_user_by_supervisor, get_users_by_supervisor
│       └── routes.py           # UPDATE: extend GET/POST/PUT/DELETE /api/v1/users with supervisor logic
```

**Frontend Organization — Extending Story 1.5 files:**
```
frontend/src/
├── features/
│   └── admin/                   # REUSE existing feature directory from Story 1.5
│       ├── components/
│       │   ├── UserTable.tsx    # NO CHANGES (already displays filtered list from backend)
│       │   ├── UserCreateForm.tsx  # UPDATE: add role-based field visibility logic
│       │   └── UserEditForm.tsx    # UPDATE: add role-based field visibility/disabling logic
│       ├── hooks/               # NO CHANGES (hooks already call routes that auto-filter)
│       └── pages/
│           └── UserManagementPage.tsx  # MINIMAL CHANGES (optionally show factory badges)
├── components/
│   └── Sidebar/
│       └── AppSidebar.tsx       # UPDATE: Admin nav item visible to admin OR supervisor
```

**Authorization Flow (Supervisor Creating User):**
```
Supervisor clicks "Create User" on UserManagementPage
  → UserCreateForm opens
    → Current user role fetched from auth context (supervisor)
      → Factory selector hidden, role dropdown filtered to non-admin roles
        → User fills email, name, password, selects non-admin role
          → Submit → useCreateUser() mutation
            → POST /api/v1/users
              → require_supervisor_or_admin() dependency
                → Extracts current user, validates supervisor or admin
                  → Routes to appropriate service function:
                    → If supervisor: create_user_by_supervisor()
                      → Validates role is NOT admin-level (is_admin_role = False)
                        → Auto-assigns factory_ids = supervisor.factory_ids
                          → Creates user, assigns role and factories
                            → Logs to AuditService (actor = supervisor)
                              → Returns UserPublic
                    → If admin: create_user_by_admin() (existing from Story 1.5)
              → Frontend: invalidates useUsers query
                → User table refreshes with new user
                  → Success toast shows "User created successfully"
```

**Authorization Flow (Supervisor Editing User):**
```
Supervisor clicks "Edit" on user row
  → UserEditForm opens, pre-populated with user data
    → Current user role fetched (supervisor)
      → Factory field disabled (display only)
        → Role dropdown filtered to non-admin roles
          → User modifies full_name or role, submits
            → useUpdateUser() mutation
              → PUT /api/v1/users/{id}
                → require_supervisor_or_admin() dependency
                  → Extracts current user (supervisor)
                    → Routes to update_user_by_supervisor()
                      → Validates target user belongs to supervisor's factories
                        → Validates role (if changed) is NOT admin-level
                          → Prevents self-editing of role/factory
                            → Updates user record
                              → Logs to AuditService (actor = supervisor)
                                → Returns updated UserPublic
                → Frontend: invalidates useUsers query
                  → User table refreshes
                    → Success toast
```

**Cross-Factory Access Prevention Flow:**
```
Supervisor from Factory A attempts to edit User B (assigned to Factory B)
  → UserEditForm attempts to open
    → OR supervisor directly calls PUT /api/v1/users/{user_b_id}
      → require_supervisor_or_admin() dependency
        → Identifies current user is supervisor
          → update_user_by_supervisor() service function
            → validate_user_in_supervisor_scope(user_b_id, supervisor_factory_scope)
              → Queries User table: user_b.factory_ids = [Factory B]
                → supervisor.factory_ids = [Factory A]
                  → No overlap → validation fails
                    → Service raises 404 (resource not found for this user)
                      → Frontend receives 404 error
                        → Toast: "User not found"
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| SQLModel | 0.0.32+ | Role model extension with is_admin_role | Use existing Role model from Story 1.3. |
| FastAPI | Latest stable | Authorization dependencies and route extensions | Extend existing routes from Story 1.5. |
| TanStack Query | Latest | Reuse existing useUsers, useCreateUser hooks | No new hooks needed. |
| TanStack Form | Latest | Reuse existing UserCreateForm, UserEditForm | Add conditional rendering logic. |
| shadcn/ui | Latest | Reuse existing UI components | No new components needed. |

**DO NOT install any new packages for this story. All dependencies are already available from Stories 1.1-1.5.**

### File Structure Requirements

**Files to CREATE (new):**
- `backend/tests/modules/users/test_supervisor_routes.py` — Supervisor-specific API tests
- `frontend/tests/features/admin/SupervisorUserManagement.test.tsx` — Supervisor UI tests
- `backend/alembic/versions/{timestamp}_add_is_admin_role_to_role_table.py` — Migration file

**Files to MODIFY (from Story 1.5):**
- `backend/app/api/deps.py` — Add require_supervisor_or_admin(), get_supervisor_factory_scope(), validate_user_in_supervisor_scope()
- `backend/app/modules/users/models.py` — Add is_admin_role boolean to Role model
- `backend/app/modules/users/service.py` — Add create_user_by_supervisor, update_user_by_supervisor, deactivate_user_by_supervisor, get_users_by_supervisor, get_assignable_roles_for_supervisor, is_role_admin_level
- `backend/app/modules/users/routes.py` — Extend GET/POST/PUT/DELETE /api/v1/users with supervisor branching logic
- `frontend/src/features/admin/components/UserCreateForm.tsx` — Add role-based field visibility
- `frontend/src/features/admin/components/UserEditForm.tsx` — Add role-based field disabling and filtering
- `frontend/src/components/Sidebar/AppSidebar.tsx` — Extend Admin nav item visibility to supervisors
- `backend/tests/conftest.py` — Add test_supervisor_user, test_supervisor_headers, test_factory_b, test_user_in_factory_b fixtures

**Role Model Extension (adds is_admin_role field):**
```python
# backend/app/modules/users/models.py
from sqlmodel import SQLModel, Field
from app.models.base import TenantModel, UUIDMixin, TimestampMixin

class Role(TenantModel, UUIDMixin, TimestampMixin, table=True):
    __tablename__ = "roles"

    name: str = Field(index=True)
    permissions: dict = Field(default={}, sa_column=Column(JSON))
    is_admin_role: bool = Field(default=False)  # NEW: identifies admin-level roles
```

**Alembic Migration for is_admin_role:**
```python
# backend/alembic/versions/{timestamp}_add_is_admin_role_to_role_table.py
"""add is_admin_role to role table

Revision ID: {generated_id}
Revises: {previous_revision}
Create Date: {timestamp}
"""
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('roles', sa.Column('is_admin_role', sa.Boolean(), nullable=False, server_default='false'))
    # Set is_admin_role = True for existing admin roles
    op.execute("UPDATE roles SET is_admin_role = true WHERE name IN ('Admin', 'Operations Manager')")

def downgrade():
    op.drop_column('roles', 'is_admin_role')
```

**Authorization Dependency (require_supervisor_or_admin):**
```python
# backend/app/api/deps.py
from fastapi import Depends, HTTPException, status
from app.models import User
from app.core.security import get_current_user

async def require_supervisor_or_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """Requires user to be either supervisor or admin."""
    if not current_user.role:
        raise HTTPException(status_code=403, detail="No role assigned")

    # Check if user has admin role OR supervisor role
    if current_user.role.is_admin_role:
        return current_user  # Admin has full access

    # Check for supervisor role (assuming "Supervisor" is the role name)
    if "supervisor" in current_user.role.name.lower():
        if not current_user.factories or len(current_user.factories) == 0:
            raise HTTPException(status_code=403, detail="Supervisor must have factory assignment")
        return current_user

    # Neither admin nor supervisor
    raise HTTPException(status_code=403, detail="Requires admin or supervisor role")

async def get_supervisor_factory_scope(
    current_user: User = Depends(require_supervisor_or_admin)
) -> list[UUID] | None:
    """Returns factory IDs supervisor can manage, or None if user is admin."""
    if current_user.role.is_admin_role:
        return None  # Admin has cross-factory access

    # Supervisor: return their assigned factory IDs
    return [factory.id for factory in current_user.factories]
```

**Supervisor Service Functions:**
```python
# backend/app/modules/users/service.py
from app.models import User, Role
from app.api.deps import get_supervisor_factory_scope
from uuid import UUID

def get_assignable_roles_for_supervisor(tenant_id: UUID, session: Session) -> list[Role]:
    """Returns roles that a supervisor can assign (non-admin roles only)."""
    return session.exec(
        select(Role).where(Role.tenant_id == tenant_id, Role.is_admin_role == False)
    ).all()

def is_role_admin_level(role_id: UUID, session: Session) -> bool:
    """Checks if given role is admin-level."""
    role = session.get(Role, role_id)
    if not role:
        return False
    return role.is_admin_role

def validate_user_in_supervisor_scope(
    target_user_id: UUID,
    supervisor_factory_ids: list[UUID],
    session: Session
) -> bool:
    """Validates target user belongs to supervisor's factories."""
    target_user = session.get(User, target_user_id)
    if not target_user:
        return False

    # Check if target user's factories overlap with supervisor's factories
    target_factory_ids = [factory.id for factory in target_user.factories]
    return any(factory_id in supervisor_factory_ids for factory_id in target_factory_ids)

def create_user_by_supervisor(
    supervisor: User,
    email: str,
    full_name: str,
    password: str,
    role_id: UUID,
    session: Session
) -> User:
    """Create user by supervisor — auto-assigns to supervisor's factories."""
    # Validate role is NOT admin-level
    if is_role_admin_level(role_id, session):
        raise AppHTTPException(403, "Supervisors cannot assign admin-level roles", "PERMISSION_DENIED")

    # Validate role belongs to supervisor's tenant
    role = session.get(Role, role_id)
    if not role or role.tenant_id != supervisor.tenant_id:
        raise AppHTTPException(400, "Role does not belong to this tenant", "CROSS_TENANT_ASSIGNMENT")

    # Auto-assign supervisor's factories to new user
    supervisor_factory_ids = [factory.id for factory in supervisor.factories]

    # Use existing create_user_by_admin function but with restricted factory_ids
    return create_user_by_admin(
        email=email,
        full_name=full_name,
        password=password,
        role_id=role_id,
        factory_ids=supervisor_factory_ids,  # Auto-assigned
        tenant_id=supervisor.tenant_id
    )

def update_user_by_supervisor(
    supervisor: User,
    target_user_id: UUID,
    full_name: str | None = None,
    role_id: UUID | None = None,
    is_active: bool | None = None,
    session: Session
) -> User:
    """Update user by supervisor — validates scope and role restrictions."""
    # Validate target user is in supervisor's scope
    supervisor_factory_ids = [factory.id for factory in supervisor.factories]
    if not validate_user_in_supervisor_scope(target_user_id, supervisor_factory_ids, session):
        raise AppHTTPException(404, "User not found", "NOT_FOUND")

    # Prevent self-editing of role
    if target_user_id == supervisor.id and role_id is not None:
        raise AppHTTPException(403, "Cannot change your own role", "PERMISSION_DENIED")

    # Validate role (if changing) is NOT admin-level
    if role_id is not None and is_role_admin_level(role_id, session):
        raise AppHTTPException(403, "Supervisors cannot assign admin-level roles", "PERMISSION_DENIED")

    # Use existing update_user_by_admin function but ignore factory_ids changes
    return update_user_by_admin(
        user_id=target_user_id,
        full_name=full_name,
        role_id=role_id,
        factory_ids=None,  # Supervisor cannot change factory assignment
        is_active=is_active,
        session=session
    )

def deactivate_user_by_supervisor(
    supervisor: User,
    target_user_id: UUID,
    session: Session
) -> None:
    """Deactivate user by supervisor — validates scope."""
    # Validate target user is in supervisor's scope
    supervisor_factory_ids = [factory.id for factory in supervisor.factories]
    if not validate_user_in_supervisor_scope(target_user_id, supervisor_factory_ids, session):
        raise AppHTTPException(404, "User not found", "NOT_FOUND")

    # Prevent self-deactivation
    if target_user_id == supervisor.id:
        raise AppHTTPException(403, "Cannot deactivate your own account", "PERMISSION_DENIED")

    # Use existing deactivate_user function
    deactivate_user(target_user_id, session)

def get_users_by_supervisor(
    supervisor: User,
    page: int = 1,
    limit: int = 20,
    session: Session
) -> dict:
    """Get users filtered by supervisor's factories."""
    supervisor_factory_ids = [factory.id for factory in supervisor.factories]

    # Query users who belong to supervisor's factories
    # Join user_factory association table to filter by factory_ids
    query = (
        select(User)
        .join(User.factories)
        .where(
            User.tenant_id == supervisor.tenant_id,
            Factory.id.in_(supervisor_factory_ids)
        )
        .distinct()
    )

    total = session.exec(select(func.count()).select_from(query.subquery())).one()
    users = session.exec(query.offset((page - 1) * limit).limit(limit)).all()

    return {
        "items": [UserPublic.from_orm(user) for user in users],
        "total": total,
        "page": page,
        "limit": limit
    }
```

**Route Extensions (branching on role):**
```python
# backend/app/modules/users/routes.py
from app.api.deps import require_supervisor_or_admin, get_supervisor_factory_scope

@router.get("/users", response_model=UsersPublicPaginated)
def list_users(
    current_user: User = Depends(require_supervisor_or_admin),
    factory_scope: list[UUID] | None = Depends(get_supervisor_factory_scope),
    page: int = 1,
    limit: int = 20,
    session: Session = Depends(get_session)
):
    """List users — admin sees all, supervisor sees only their factory users."""
    if factory_scope is None:
        # Admin: cross-factory access
        return get_users_by_tenant(current_user.tenant_id, page, limit, session)
    else:
        # Supervisor: factory-scoped
        return get_users_by_supervisor(current_user, page, limit, session)

@router.post("/users", response_model=UserPublic)
def create_user(
    user_in: UserCreateByAdmin,  # Reuse existing schema from Story 1.5
    current_user: User = Depends(require_supervisor_or_admin),
    factory_scope: list[UUID] | None = Depends(get_supervisor_factory_scope),
    session: Session = Depends(get_session)
):
    """Create user — admin can assign any factory/role, supervisor auto-assigns their factory and can only assign non-admin roles."""
    if factory_scope is None:
        # Admin: use existing create_user_by_admin
        return create_user_by_admin(
            email=user_in.email,
            full_name=user_in.full_name,
            password=user_in.password,
            role_id=user_in.role_id,
            factory_ids=user_in.factory_ids,
            tenant_id=current_user.tenant_id,
            session=session
        )
    else:
        # Supervisor: use create_user_by_supervisor (ignores factory_ids from request)
        return create_user_by_supervisor(
            supervisor=current_user,
            email=user_in.email,
            full_name=user_in.full_name,
            password=user_in.password,
            role_id=user_in.role_id,
            session=session
        )

@router.put("/users/{user_id}", response_model=UserPublic)
def update_user(
    user_id: UUID,
    user_in: UserUpdateByAdmin,  # Reuse existing schema from Story 1.5
    current_user: User = Depends(require_supervisor_or_admin),
    factory_scope: list[UUID] | None = Depends(get_supervisor_factory_scope),
    session: Session = Depends(get_session)
):
    """Update user — admin can update all fields, supervisor can update limited fields for in-scope users."""
    if factory_scope is None:
        # Admin: use existing update_user_by_admin
        return update_user_by_admin(
            user_id=user_id,
            full_name=user_in.full_name,
            role_id=user_in.role_id,
            factory_ids=user_in.factory_ids,
            is_active=user_in.is_active,
            session=session
        )
    else:
        # Supervisor: use update_user_by_supervisor (validates scope, ignores factory_ids)
        return update_user_by_supervisor(
            supervisor=current_user,
            target_user_id=user_id,
            full_name=user_in.full_name,
            role_id=user_in.role_id,
            is_active=user_in.is_active,
            session=session
        )

@router.delete("/users/{user_id}", status_code=204)
def deactivate_user_endpoint(
    user_id: UUID,
    current_user: User = Depends(require_supervisor_or_admin),
    factory_scope: list[UUID] | None = Depends(get_supervisor_factory_scope),
    session: Session = Depends(get_session)
):
    """Deactivate user — admin can deactivate any user, supervisor can deactivate in-scope users."""
    if factory_scope is None:
        # Admin: use existing deactivate_user
        deactivate_user(user_id, session)
    else:
        # Supervisor: use deactivate_user_by_supervisor (validates scope)
        deactivate_user_by_supervisor(current_user, user_id, session)

    return Response(status_code=204)
```

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/modules/users/test_supervisor_routes.py` — Supervisor-specific API tests:
  - `test_supervisor_list_users_returns_only_factory_users` — validates factory scoping in GET /users
  - `test_supervisor_cannot_see_users_from_other_factory` — cross-factory isolation
  - `test_supervisor_create_user_auto_assigns_supervisor_factory` — validates POST /users auto-assignment
  - `test_supervisor_cannot_assign_admin_role` — validates role restriction in POST /users
  - `test_supervisor_cannot_assign_user_to_different_factory` — validates factory restriction
  - `test_supervisor_cannot_edit_user_from_other_factory` — validates PUT /users scope check (returns 404)
  - `test_supervisor_cannot_edit_own_role` — validates self-editing prevention in PUT /users
  - `test_supervisor_cannot_edit_own_factory` — validates self-editing prevention
  - `test_supervisor_cannot_deactivate_self` — validates self-deactivation prevention in DELETE /users
  - `test_supervisor_deactivate_user_in_scope` — happy path DELETE /users
  - `test_supervisor_actions_logged_to_audit` — validates audit logging for all supervisor actions
  - `test_admin_can_still_manage_all_users` — regression test that admin permissions are unchanged
  - `test_supervisor_role_dropdown_excludes_admin_roles` — validates get_assignable_roles_for_supervisor
  - `test_is_role_admin_level_function` — validates is_role_admin_level helper
- `tests/conftest.py` — Updated fixtures:
  - `test_supervisor_user` fixture: creates user with Supervisor role, assigned to test_factory
  - `test_supervisor_headers` fixture: auth headers for supervisor user
  - `test_factory_b` fixture: second factory in same tenant for cross-factory tests
  - `test_user_in_factory_b` fixture: user assigned to factory_b for isolation testing
  - `test_admin_role` fixture: role with is_admin_role=True
  - `test_supervisor_role` fixture: role with is_admin_role=False

**Test Coverage Targets:**
- Supervisor CRUD: all endpoints with supervisor user context
- Factory scoping: supervisor can only see/manage users in their factories
- Cross-factory isolation: supervisor cannot access users from other factories
- Role restrictions: supervisor cannot assign admin-level roles
- Self-editing prevention: supervisor cannot change own role or factory
- Self-deactivation prevention: supervisor cannot deactivate themselves
- Audit logging: verify logs created for all supervisor actions
- Admin regression: ensure admin permissions unchanged from Story 1.5
- All existing tests (from Stories 1.1-1.5) must continue to pass

**Frontend Tests:**
- Component test for supervisor viewing factory-scoped user list
- Component test for supervisor create form hiding factory selector
- Component test for supervisor create form filtering admin roles
- Component test for supervisor edit form disabling factory field
- Component test for supervisor edit form filtering admin roles

### Previous Story Intelligence (Stories 1.1, 1.2, 1.3, 1.4 & 1.5)

**Key Learnings from Previous Stories:**

1. **User Management Foundation (Story 1.5):** Story 1.5 created the base user management functionality for admins. This story extends it for supervisors. DO NOT duplicate routes or UI components — extend the existing ones with role-based branching.

2. **Factory Assignment Pattern (Story 1.4):** User has many-to-many relationship with Factory via user_factory association table. Supervisors have their own factory assignment which determines the scope of users they can manage.

3. **Role Assignment Pattern (Story 1.3):** User has role_id FK to Role table. This story adds is_admin_role boolean to Role for distinguishing admin vs non-admin roles.

4. **TenantModel Pattern (Story 1.2):** All resources scoped by tenant_id. Supervisor user management adds a second scoping dimension: factory_id.

5. **Dependency Injection Pattern (Stories 1.3/1.4):** Use FastAPI Depends() for authorization checks. This story adds require_supervisor_or_admin() and get_supervisor_factory_scope() dependencies.

6. **AppHTTPException for Errors (Stories 1.1/1.2/1.3/1.5):** Use structured errors with status code, detail, and code. This story uses same pattern for supervisor permission denials.

7. **Audit Logging Pattern (Story 1.5):** All user management actions must be audit-logged. This story extends audit logging to capture supervisor actions.

8. **CamelModel for API Schemas (Stories 1.1/1.3/1.5):** Reuse existing UserCreateByAdmin, UserUpdateByAdmin, UsersPublicPaginated schemas from Story 1.5. Do NOT create new schemas.

9. **Frontend Role Context (Story 1.3):** Frontend can access current user's role from auth context. Use this to conditionally render UI elements based on admin vs supervisor role.

10. **Soft Delete Pattern (Story 1.5):** User deletion is soft delete (is_active=False). Supervisors use same deactivate_user function but with factory scope validation.

11. **Self-Referential Prevention (Story 1.5):** Admin cannot deactivate themselves. Extend this to supervisors: cannot deactivate self, cannot edit own role or factory.

12. **Superuser Bypass (Story 1.3):** Superuser bypasses all permission checks. Superuser can act as admin with cross-factory access (is_admin_role logic not applicable to superuser).

13. **TanStack Query Mutation Pattern (Stories 1.3/1.5):** Use useMutation for POST/PUT/DELETE, invalidate useUsers query on success for automatic UI refresh. No changes needed for this story.

14. **Test Fixture Composition (Stories 1.1-1.5):** Tests use fixtures for test_tenant, test_user, test_factory, test_role. This story adds test_supervisor_user, test_factory_b for cross-factory tests.

15. **Migration Pattern (Stories 1.2/1.3/1.4):** Use Alembic for schema changes. This story adds migration for is_admin_role field on Role table.

### Git Intelligence

**Recent Commit Patterns (from git log):**
- `bc12e8d` — Story 1.2 completion (rebrand + multi-tenant isolation)
- Backend changes typically span: models, schemas, service, routes, deps, tests
- Frontend changes typically span: components, hooks, pages, sidebar
- Migration files added for all model schema changes
- Tests are comprehensive and cover happy path + edge cases + cross-tenant isolation

**Code Patterns Established:**
- Extend existing routes with role-based branching, not create new routes
- Use dependency injection for authorization (Depends())
- Service layer contains business logic, routes are thin wrappers
- Frontend components use conditional rendering based on user role
- All errors use AppHTTPException with structured format
- All mutations invalidate relevant queries for automatic UI refresh

### Future Story Awareness

**What Story 1.7 (Password Reset) will integrate:**
- Password reset flow allows users to reset their own password
- Both admin-created and supervisor-created users can use password reset
- Story 1.7 is independent of this story (no integration dependencies)

**What Story 1.8 (Platform Services Infrastructure) provides:**
- Full AuditService implementation with dual logging (DB + stdout)
- If Story 1.8 is not complete, use minimal audit logging from Story 1.5
- Audit logs should be structured to match Story 1.8 schema for forward compatibility

**What Epic 2+ stories will rely on:**
- Factory-scoped data access for supervisors extends to all modules (Color Lab, QC, etc.)
- Supervisors will see only data from their assigned factories in all feature modules
- The factory scoping pattern established here (get_supervisor_factory_scope dependency) will be reused across all domain modules

### References

- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.6] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/architecture.md#Authentication & Security] — RBAC flow, dependency injection patterns
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Multi-tenant + factory scoping
- [Source: _bmad-output/planning-artifacts/prd.md#User & Tenant Management] — FR46 (supervisor factory-scoped user management)
- [Source: _bmad-output/implementation-artifacts/1-5-admin-user-management.md] — Admin user management foundation (EXTENDS this)
- [Source: _bmad-output/implementation-artifacts/1-4-factory-hierarchy-data-scoping.md] — Factory assignment pattern, user-factory association
- [Source: _bmad-output/implementation-artifacts/1-3-role-based-module-access-control.md] — Role model, RBAC patterns
- [Source: _bmad-output/implementation-artifacts/1-2-multi-tenant-data-isolation.md] — TenantModel, query scoping patterns
- [Source: _bmad-output/implementation-artifacts/1-1-project-initialization-user-registration.md] — AppHTTPException, password hashing

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List
