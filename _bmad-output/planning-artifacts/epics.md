---
stepsCompleted:
  - step-01-validate-prerequisites
  - step-02-design-epics
  - step-03-create-stories
  - step-04-final-validation
inputDocuments:
  - prd.md
  - architecture.md
validationStatus: PASSED
totalEpics: 6
totalStories: 29
totalFRsCovered: 48
---

# Denim AI Supply Chain Manager - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for Denim AI Supply Chain Manager, decomposing the requirements from the PRD and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

**Authentication & Access Control (6 FRs)**
- FR1: Users can register and log in with email and password credentials
- FR2: Users can reset their password via email verification
- FR3: Authenticated sessions persist across browser sessions until explicitly logged out or expired
- FR4: Users can only access platform modules permitted by their assigned role
- FR5: Users scoped to a single factory can only view data from that factory
- FR6: Company-level users can view data across all factories within their tenant

**Color Lab & Shade Management (10 FRs)**
- FR7: Color lab technicians can upload a reference image and register it as a master sample with a style code and name
- FR8: The system extracts LAB color values and identifies dominant color zones (darkest to lightest) from uploaded images
- FR9: Color lab technicians can compare a production sample image against a selected master sample
- FR10: The system calculates Delta E per color zone using CIEDE2000 and returns PASS/FAIL/WARNING status
- FR11: Color lab technicians can generate a denim processing recipe based on a target color image
- FR12: The recipe engine suggests dry processes (laser, whiskers, grinding) and wet processes (enzyme wash, stone wash, bleach) with concentrations and parameters
- FR13: Color lab technicians can analyze a production batch and receive corrective action recommendations
- FR14: Users can view a complete history of all color comparisons with results
- FR15: Users can view all generated recipes with their target colors and confidence scores
- FR16: Users can view color lab statistics (checks performed, pass rates)

**Quality Control & Defect Detection (8 FRs)**
- FR17: QC inspectors can upload a fabric image (JPEG, PNG) for defect analysis
- FR18: The system detects and classifies defects across 6 categories (structural, stains, color, weaving, finishing, stitching) and 18+ defect types
- FR19: The system returns defect locations with bounding boxes, severity levels (low/medium/high), and repairability status for each detected defect
- FR20: The system generates a quality score (0-100) and pass/fail decision per inspection
- FR21: The system provides actionable recommendations based on detected defects
- FR22: QC inspectors can view their complete inspection history with filtering by date, result, and defect type
- FR23: Users can view aggregated defect statistics and trends
- FR24: The system generates a critical alert when high-severity defects are detected

**Production Delay Prediction (6 FRs)**
- FR25: Production planners can input order parameters (quantity, complexity, washes, colors, sizes) and capacity metrics to predict production timeline
- FR26: The system returns estimated completion days with confidence intervals (low/high range)
- FR27: The system assigns a risk level (low/medium/high) to each prediction
- FR28: The system identifies specific risk factors contributing to potential delays with severity ratings
- FR29: Users can re-run predictions with updated parameters to evaluate what-if scenarios
- FR30: Users can view model performance metrics (MAE, RMSE, R2)

**Dashboard & Analytics (7 FRs)**
- FR31: Users can view a unified dashboard showing key metrics across all platform modules
- FR32: The dashboard displays production efficiency data with configurable time ranges (7D/30D/3M)
- FR33: The dashboard shows quality control summary (pass rate, inspections count, defects found)
- FR34: The dashboard shows color lab summary (checks today, pass rate)
- FR35: The dashboard shows active delays with affected unit counts
- FR36: Users can navigate to any feature module directly from the dashboard
- FR37: The dashboard displays active alerts with severity indicators

**Alert Management (5 FRs)**
- FR38: The system generates alerts from production, quality, color, and delay events
- FR39: Alerts have severity levels (critical, warning, info) and source attribution
- FR40: Users can view, acknowledge, and resolve alerts
- FR41: Users can browse alert history with pagination
- FR42: Alert status tracks lifecycle (active, acknowledged, resolved)

**User & Tenant Management (6 FRs)**
- FR43: Admins can create, edit, and deactivate user accounts within their tenant
- FR44: Admins can define roles with configurable module access permissions
- FR45: Admins can assign users to specific factories and roles
- FR46: Supervisors can manage users within their assigned factory
- FR47: The platform enforces complete data isolation between tenants
- FR48: All resources (samples, inspections, predictions, alerts) are scoped to the owning tenant

### NonFunctional Requirements

**Performance (5 NFRs)**
- NFR1: API response times: color analysis <500ms, defect detection <800ms, delay prediction <150ms, dashboard aggregation <300ms per request
- NFR2: Image upload and processing: complete analysis returned within 3 seconds of upload for single images
- NFR3: Dashboard loads within 2 seconds on initial page load
- NFR4: System supports 50 concurrent users per tenant without performance degradation
- NFR5: ML model inference runs within the API response time targets without queuing under normal load

**Security (8 NFRs)**
- NFR6: All data encrypted in transit (TLS 1.2+) and at rest
- NFR7: JWT tokens expire after 8 hours of inactivity; refresh tokens expire after 30 days
- NFR8: Tenant data isolation enforced at the query layer - no cross-tenant data leakage under any condition
- NFR9: Passwords hashed using industry-standard algorithms (bcrypt or equivalent)
- NFR10: Failed login attempts rate-limited (5 attempts per 5-minute window per account)
- NFR11: Uploaded images stored in tenant-scoped storage with access controls
- NFR12: API endpoints validate tenant context on every request
- NFR13: Audit logging for authentication events and administrative actions (user creation, role changes, deactivation)

**Scalability (4 NFRs)**
- NFR14: System supports up to 20 tenants with up to 5 factories each in initial deployment
- NFR15: Database architecture supports horizontal scaling for future growth
- NFR16: Image storage supports accumulation of up to 100,000 images per tenant per year
- NFR17: ML model serving can be scaled independently of the application layer

**Reliability (4 NFRs)**
- NFR18: 99.5% platform uptime during factory operating hours (6 AM - 10 PM local time)
- NFR19: Graceful degradation: if ML model service is temporarily unavailable, platform remains accessible for viewing history and dashboards
- NFR20: Database backups performed daily with 30-day retention
- NFR21: No data loss on system failure - all inspections, comparisons, and predictions persist once submitted

### Additional Requirements

**From Architecture - Starter Template:**
- Project must be initialized from the Official Full-Stack FastAPI Template (https://github.com/fastapi/full-stack-fastapi-template) - this impacts Epic 1 Story 1
- Tech stack: Python 3.12+ (FastAPI), TypeScript (React 19+ with Vite), PostgreSQL, Docker Compose
- ORM: SQLModel (SQLAlchemy 2.0) with Alembic migrations
- Styling: Tailwind CSS 4.x with shadcn/ui
- Testing: Pytest (backend), Playwright (E2E)
- Routing: TanStack Router (frontend)
- State management: TanStack Query (server state) + Zustand (client state) + TanStack Form (forms)

**From Architecture - Infrastructure & Data:**
- Multi-tenant isolation via shared DB with tenant_id column on all tables
- Storage abstraction layer (LocalStorageBackend for MVP, S3-ready interface)
- Tenant-scoped storage paths: /{tenant_id}/{module}/{filename}
- Job tracking system (jobs table with status lifecycle: pending/processing/completed/failed)
- Background task pattern for ML inference (upload returns job ID, result via WebSocket)
- ML model loading configuration (startup vs. lazy per model)
- In-memory rate limiting middleware (5 attempts/5 min)
- Dual audit logging (DB table + structured JSON stdout)

**From Architecture - Communication & API:**
- API versioning via URL prefix: /api/v1/
- WebSocket endpoint (/ws) for real-time: job completion, alerts, dashboard updates
- Tenant-scoped WebSocket channels
- Structured error responses: { detail, code, field }
- Direct multipart image upload to API
- JSON fields use camelCase (Pydantic alias_generator)
- API endpoints use snake_case plural nouns
- ISO 8601 date/time format

**From Architecture - Implementation Sequence:**
1. Starter template initialization
2. Multi-tenant data model (TenantModel base class)
3. RBAC extension (JWT + DB permission resolution)
4. Storage abstraction layer
5. Job tracking system
6. WebSocket infrastructure
7. ML model loading framework
8. Domain modules (Color Lab, QC, Delay Predictor, Dashboard, Alerts)

**From Architecture - Frontend Patterns:**
- By-feature organization under features/ directory
- WebSocket events trigger TanStack Query invalidation for auto UI refresh
- Skeleton components for initial loads, inline spinners for mutations
- Per-route error boundaries
- Frontend reconnection logic with exponential backoff for WebSocket

### FR Coverage Map

| FR | Epic | Description |
|---|---|---|
| FR1 | Epic 1 | Email/password registration and login |
| FR2 | Epic 1 | Password reset via email |
| FR3 | Epic 1 | Persistent authenticated sessions |
| FR4 | Epic 1 | Role-based module access |
| FR5 | Epic 1 | Factory-scoped data visibility |
| FR6 | Epic 1 | Company-level cross-factory visibility |
| FR7 | Epic 2 | Master sample upload and registration |
| FR8 | Epic 2 | LAB color extraction and zone identification |
| FR9 | Epic 2 | Production sample comparison against master |
| FR10 | Epic 2 | Delta E (CIEDE2000) calculation with PASS/FAIL/WARNING |
| FR11 | Epic 2 | Recipe generation from target color |
| FR12 | Epic 2 | Dry/wet process recipe suggestions |
| FR13 | Epic 2 | Batch analysis with corrective actions |
| FR14 | Epic 2 | Color comparison history |
| FR15 | Epic 2 | Recipe history with confidence scores |
| FR16 | Epic 2 | Color lab statistics |
| FR17 | Epic 3 | Fabric image upload for analysis |
| FR18 | Epic 3 | 6-category / 18+ type defect classification |
| FR19 | Epic 3 | Bounding boxes, severity, repairability |
| FR20 | Epic 3 | Quality score and pass/fail |
| FR21 | Epic 3 | Actionable defect recommendations |
| FR22 | Epic 3 | Inspection history with filtering |
| FR23 | Epic 3 | Aggregated defect statistics and trends |
| FR24 | Epic 3 | Critical alert generation for severe defects |
| FR25 | Epic 4 | Order parameter input for prediction |
| FR26 | Epic 4 | Estimated days with confidence intervals |
| FR27 | Epic 4 | Risk level assignment |
| FR28 | Epic 4 | Risk factor identification |
| FR29 | Epic 4 | What-if scenario re-prediction |
| FR30 | Epic 4 | Model performance metrics |
| FR31 | Epic 5 | Unified cross-module dashboard |
| FR32 | Epic 5 | Production efficiency with time ranges |
| FR33 | Epic 5 | Quality control summary |
| FR34 | Epic 5 | Color lab summary |
| FR35 | Epic 5 | Active delays summary |
| FR36 | Epic 5 | Module navigation from dashboard |
| FR37 | Epic 5 | Active alerts on dashboard |
| FR38 | Epic 6 | Cross-module alert generation |
| FR39 | Epic 6 | Severity levels and source attribution |
| FR40 | Epic 6 | View, acknowledge, resolve alerts |
| FR41 | Epic 6 | Alert history with pagination |
| FR42 | Epic 6 | Alert lifecycle tracking |
| FR43 | Epic 1 | Admin user CRUD |
| FR44 | Epic 1 | Configurable role permissions |
| FR45 | Epic 1 | User-to-factory and role assignment |
| FR46 | Epic 1 | Supervisor factory-scoped user management |
| FR47 | Epic 1 | Complete tenant data isolation |
| FR48 | Epic 1 | Tenant-scoped resource ownership |

## Epic List

### Epic 1: Platform Foundation & User Access
Users can register, log in, and manage sessions. Admins can create users, assign roles and factory permissions, and manage tenant-scoped access. Multi-tenant isolation is established.
**FRs covered:** FR1, FR2, FR3, FR4, FR5, FR6, FR43, FR44, FR45, FR46, FR47, FR48

### Epic 2: Color Lab & Shade Management
Color lab technicians can upload master samples, compare production samples using Delta E (CIEDE2000), generate denim processing recipes, receive corrective action recommendations, and track color lab performance.
**FRs covered:** FR7, FR8, FR9, FR10, FR11, FR12, FR13, FR14, FR15, FR16

### Epic 3: Quality Control & Defect Detection
QC inspectors can upload fabric images for AI-powered defect detection across 18+ types, receive quality scores with bounding boxes and severity ratings, view inspection history and trends, and trigger critical alerts for severe defects.
**FRs covered:** FR17, FR18, FR19, FR20, FR21, FR22, FR23, FR24

### Epic 4: Production Delay Prediction
Production planners can input order parameters and capacity metrics to predict completion timelines, assess risk levels, identify bottleneck factors, and run what-if scenarios.
**FRs covered:** FR25, FR26, FR27, FR28, FR29, FR30

### Epic 5: Dashboard & Operational Visibility
All users can view a unified dashboard with cross-module metrics, production efficiency trends, quality/color/delay summaries, active alerts, and navigate directly to any module.
**FRs covered:** FR31, FR32, FR33, FR34, FR35, FR36, FR37

### Epic 6: Alert Management & Notifications
Users can view, acknowledge, and resolve alerts from all platform modules with severity classification, source attribution, lifecycle tracking, and browsable history.
**FRs covered:** FR38, FR39, FR40, FR41, FR42

## Epic 1: Platform Foundation & User Access

Users can register, log in, and manage sessions. Admins can create users, assign roles and factory permissions, and manage tenant-scoped access. Multi-tenant isolation is established.

### Story 1.1: Project Initialization & User Registration

As a **new user**,
I want to **register an account and log in with my email and password**,
So that **I can access the platform securely**.

**Acceptance Criteria:**

**Given** the Full-Stack FastAPI Template has been initialized as the project foundation
**When** a user submits a registration form with email and password
**Then** a new user account is created with bcrypt-hashed password
**And** the user receives confirmation of successful registration

**Given** a registered user
**When** they submit valid email and password on the login page
**Then** they receive a JWT access token (8-hour expiry) and refresh token (30-day expiry)
**And** the session persists across browser sessions until logout or expiry (FR3)

**Given** a user with an active session
**When** they click logout
**Then** the session is terminated and they are redirected to the login page

**Given** a user submits invalid credentials
**When** 5 failed attempts occur within 5 minutes
**Then** further login attempts are rate-limited for that account (NFR10)

**Given** a login or registration event
**When** the action completes (success or failure)
**Then** an audit log entry is recorded (NFR13)

**Implementation Notes:**
- Initialize project from Official Full-Stack FastAPI Template (https://github.com/fastapi/full-stack-fastapi-template)
- Creates: User table (from template), auth routes (POST /api/v1/login, POST /api/v1/register)
- Frontend: LoginPage, RegisterPage under features/auth/
- Rate limiting via in-memory FastAPI middleware
- All communication over TLS 1.2+ (NFR6)

### Story 1.2: Multi-Tenant Data Isolation

As a **platform operator**,
I want **each customer organization to have completely isolated data**,
So that **no tenant can access another tenant's information** (FR47, FR48).

**Acceptance Criteria:**

**Given** the platform has multiple tenants
**When** any API request is made
**Then** the tenant context is derived from the authenticated user's JWT
**And** all database queries are automatically scoped by tenant_id

**Given** a tenant with users and resources
**When** a user from a different tenant attempts to access those resources
**Then** the request returns 404 (resource not found) - never revealing cross-tenant data

**Given** a new resource is created (any table)
**When** the record is persisted
**Then** the tenant_id is automatically set from the authenticated session
**And** the resource is only visible to users within that tenant

**Given** the database schema
**When** a new domain model is created in any future story
**Then** it inherits from TenantModel base class which enforces tenant_id column and UUID primary key

**Implementation Notes:**
- Creates: Tenant table, TenantModel base class in models/base.py with tenant_id, TimestampMixin, UUIDMixin
- Extends: core/deps.py with get_tenant dependency that extracts tenant from JWT
- Alters: User table to add tenant_id foreign key
- All queries use tenant_id filter via dependency injection

### Story 1.3: Role-Based Module Access Control

As a **platform administrator**,
I want to **define roles with configurable module access permissions**,
So that **each user can only access the platform features appropriate to their role** (FR4, FR44).

**Acceptance Criteria:**

**Given** the platform has defined roles (QC Inspector, Color Lab Technician, Production Planner, Factory Supervisor, Admin/Operations Manager)
**When** a user with a specific role attempts to access a module
**Then** access is granted only if their role has permission for that module

**Given** an admin user
**When** they configure a role's module permissions (Color Lab, Quality Control, Delay Predictor, Dashboard, Alerts)
**Then** the permissions are saved and take effect immediately on the next request (no token refresh needed)

**Given** a user without permission for a specific module
**When** they attempt to access that module's API endpoints
**Then** they receive a 403 Forbidden response with structured error: { "detail": "Insufficient permissions", "code": "PERMISSION_DENIED" }

**Given** a user without permission for a module
**When** the frontend renders the navigation
**Then** the restricted module is hidden from the sidebar and dashboard quick-access

**Implementation Notes:**
- Creates: Role table, Permission table, user-role association
- Extends: core/deps.py with require_permission() FastAPI dependency
- RBAC flow: JWT -> extract user_id + tenant_id -> resolve role/permissions from DB -> route-level check via Depends()
- Frontend: Auth-aware sidebar that filters modules by user permissions

### Story 1.4: Factory Hierarchy & Data Scoping

As a **factory-level user**,
I want to **see only the data from my assigned factory**,
So that **I focus on my own factory's operations without confusion** (FR5).

As a **company-level user**,
I want to **see data across all factories in my organization**,
So that **I can oversee the entire operation** (FR6).

**Acceptance Criteria:**

**Given** a user assigned to a specific factory
**When** they query any data endpoint (inspections, samples, predictions, etc.)
**Then** results are filtered to only their assigned factory

**Given** a company-level user (Admin/Operations Manager)
**When** they query any data endpoint
**Then** results include data from all factories within their tenant

**Given** a tenant with multiple factories
**When** an admin views the factory list
**Then** all factories within the tenant are displayed with their status

**Given** a factory-scoped user
**When** they attempt to access data from a different factory
**Then** the data is not returned (filtered out at query layer)

**Implementation Notes:**
- Creates: Factory table (id, tenant_id, name, status, created_at), user-factory association
- Extends: core/deps.py to resolve factory_ids alongside tenant_id and role
- Factory-scoped users get both tenant_id AND factory_id query filters
- Company-level users skip factory filter (per Architecture gap resolution)

### Story 1.5: Admin User Management

As an **administrator**,
I want to **create, edit, and deactivate user accounts and assign them to factories and roles**,
So that **I can onboard team members and control their platform access** (FR43, FR45).

**Acceptance Criteria:**

**Given** an authenticated admin user
**When** they submit a new user form with email, name, role, and factory assignment
**Then** a new user account is created within the admin's tenant
**And** the user is assigned to the specified factory and role

**Given** an admin viewing the user list
**When** they select a user to edit
**Then** they can update the user's role, factory assignment, and active status

**Given** an admin deactivating a user
**When** the deactivation is confirmed
**Then** the user can no longer log in
**And** an audit log entry is recorded for the deactivation (NFR13)

**Given** an admin creating or modifying a user
**When** the action completes
**Then** an audit log entry records the admin who made the change, the action taken, and the timestamp

**Given** an admin from Tenant A
**When** they attempt to manage users
**Then** they can only see and manage users within Tenant A

**Implementation Notes:**
- API: GET/POST /api/v1/users, PUT/PATCH /api/v1/users/{id}, DELETE /api/v1/users/{id} (soft delete/deactivate)
- Frontend: UserManagementPage with UserTable, user create/edit forms under features/admin/
- Audit logging for all admin actions

### Story 1.6: Supervisor User Management

As a **factory supervisor**,
I want to **manage users within my assigned factory**,
So that **I can onboard and adjust my team without waiting for a company admin** (FR46).

**Acceptance Criteria:**

**Given** an authenticated supervisor user
**When** they access the user management page
**Then** they can only see users assigned to their factory

**Given** a supervisor
**When** they create a new user
**Then** the user is automatically scoped to the supervisor's factory
**And** the supervisor can only assign roles that are equal to or below their own permission level

**Given** a supervisor
**When** they attempt to view or manage users from another factory
**Then** those users are not visible and the action is denied

**Given** a supervisor managing a user
**When** the action completes
**Then** an audit log entry is recorded

**Implementation Notes:**
- Extends: User management routes with supervisor permission checks
- Reuses: Same UserManagementPage filtered by factory scope
- Supervisors cannot create admin-level users or modify their own permissions

### Story 1.7: Password Reset via Email

As a **user who has forgotten their password**,
I want to **reset my password via email verification**,
So that **I can regain access to my account** (FR2).

**Acceptance Criteria:**

**Given** a registered user
**When** they submit their email on the password reset page
**Then** a password reset email is sent with a secure, time-limited token
**And** the response does not reveal whether the email exists (security)

**Given** a user with a valid reset token
**When** they submit a new password
**Then** their password is updated (bcrypt hashed)
**And** all existing sessions are invalidated

**Given** a user with an expired or invalid reset token
**When** they attempt to use it
**Then** they receive an error message and must request a new reset

**Given** a password reset event
**When** the reset completes successfully
**Then** an audit log entry is recorded

**Implementation Notes:**
- API: POST /api/v1/password-reset (request), POST /api/v1/password-reset/confirm (with token)
- Frontend: PasswordResetPage, PasswordResetConfirmPage under features/auth/
- Starter template may already include this flow - extend as needed

### Story 1.8: Platform Services Infrastructure

As a **platform user**,
I want **the platform to support real-time notifications, file storage, and background processing**,
So that **ML-powered features in later modules can deliver results asynchronously and files are managed securely**.

**Acceptance Criteria:**

**Given** the storage abstraction layer is implemented
**When** a file is saved via StorageBackend.save()
**Then** it is stored at the tenant-scoped path /{tenant_id}/{module}/{filename}
**And** it can be retrieved via StorageBackend.get() and get_url()

**Given** a background job is dispatched via JobManager
**When** the job is created
**Then** a job record is persisted with status pending and a job_id is returned
**And** the job progresses through processing -> completed or failed

**Given** a job completes
**When** the result is ready
**Then** a WebSocket event (job.completed or job.failed) is pushed to the user's tenant channel

**Given** an authenticated user
**When** they connect to the WebSocket endpoint (/ws)
**Then** they receive only events scoped to their tenant
**And** the connection authenticates via JWT

**Given** a WebSocket connection drops
**When** the frontend detects disconnection
**Then** it reconnects with exponential backoff

**Given** an administrative or security-relevant action occurs
**When** the audit service records it
**Then** the event is written to both the audit_log DB table and structured JSON stdout

**Implementation Notes:**
- Creates: services/storage.py (StorageBackend abstract, LocalStorageBackend), services/job_manager.py (Job table, dispatch), services/ws_manager.py (WebSocket manager, tenant channels), services/audit.py (dual logging), ws/routes.py (/ws endpoint)
- Creates: Job table (id, tenant_id, type, status, input_params, result, error, created_at, completed_at)
- Creates: audit_log table (id, tenant_id, user_id, action, resource_type, resource_id, details, timestamp)
- Polling fallback: GET /api/v1/jobs/{id} for when WebSocket is unavailable

## Epic 2: Color Lab & Shade Management

Color lab technicians can upload master samples, compare production samples using Delta E (CIEDE2000), generate denim processing recipes, receive corrective action recommendations, and track color lab performance.

### Story 2.1: Master Sample Upload & Registration

As a **color lab technician**,
I want to **upload a reference image and register it as a master sample with a style code and name**,
So that **I have a digital color standard to compare production samples against** (FR7, FR8).

**Acceptance Criteria:**

**Given** an authenticated color lab technician
**When** they upload a reference image (JPEG/PNG) with a style code and sample name
**Then** the image is stored via StorageBackend at /{tenant_id}/color_lab/{filename}
**And** a MasterSample record is created with the style code, name, and image reference

**Given** an uploaded master sample image
**When** the system processes the image
**Then** LAB color values are extracted from the image
**And** dominant color zones are identified from darkest to lightest (up to 4 zones)
**And** the extracted color data is stored with the master sample record

**Given** a color lab technician
**When** they view the master samples list
**Then** they see all master samples within their tenant with style codes, names, thumbnails, and color zone previews

**Given** a color lab technician from Factory A
**When** they view master samples
**Then** they only see samples scoped to their tenant (and factory if factory-scoped)

**Given** the color analysis service is temporarily unavailable
**When** a user uploads a master sample
**Then** the image is stored and the sample is saved with a pending status
**And** the user is informed that color extraction will complete when the service is available (NFR19)

**Implementation Notes:**
- Creates: MasterSample model (id, tenant_id, factory_id, style_code, name, image_path, lab_values, color_zones, status, created_at)
- API: POST /api/v1/master_samples, GET /api/v1/master_samples, GET /api/v1/master_samples/{id}
- Backend: ColorAnalysisService with LAB extraction (algorithmic - no ML model file, lazy loading per Architecture)
- Frontend: MasterSampleCard, upload form under features/color-lab/
- Uses: StorageBackend (from Story 1.8), background job pattern for extraction

### Story 2.2: Shade Comparison & Delta E Analysis

As a **color lab technician**,
I want to **compare a production sample image against a selected master sample**,
So that **I can objectively determine if the production color meets the target specification** (FR9, FR10).

**Acceptance Criteria:**

**Given** a color lab technician with an existing master sample
**When** they upload a production sample image and select a master sample for comparison
**Then** a background job is dispatched and a job ID is returned immediately

**Given** a shade comparison job completes
**When** the result is delivered (via WebSocket or polling)
**Then** Delta E is calculated per color zone using CIEDE2000
**And** each zone receives a status: PASS (Delta E < 2.0), WARNING (2.0-3.0), or FAIL (> 3.0)
**And** an overall comparison result (PASS/FAIL/WARNING) is determined

**Given** a completed comparison
**When** the technician views the result
**Then** they see side-by-side images, per-zone Delta E values, per-zone status, and overall result

**Given** a comparison with any zone in FAIL status
**When** the result is displayed
**Then** the failing zones are visually highlighted with the Delta E gap indicated

**Given** the color analysis service is temporarily unavailable
**When** a comparison is requested
**Then** the user receives a SERVICE_UNAVAILABLE message with a graceful degradation notice (NFR19)

**Implementation Notes:**
- Creates: ColorComparison model (id, tenant_id, factory_id, master_sample_id, production_image_path, delta_e_values, zone_statuses, overall_status, created_at)
- API: POST /api/v1/comparisons, GET /api/v1/comparisons/{id}
- Backend: CIEDE2000 calculation in ColorAnalysisService (algorithmic, <500ms target per NFR1)
- Frontend: ComparisonView with side-by-side display under features/color-lab/
- Uses: JobManager + WebSocket for async delivery

### Story 2.3: Recipe Generation Engine

As a **color lab technician**,
I want to **generate a denim processing recipe based on a target color image**,
So that **I can achieve the desired color with specific process parameters instead of trial and error** (FR11, FR12).

**Acceptance Criteria:**

**Given** a color lab technician
**When** they upload a target color image and request recipe generation
**Then** the system analyzes the target color and generates a denim processing recipe

**Given** a generated recipe
**When** the technician views the result
**Then** the recipe includes dry processes (laser intensity, whisker patterns, grinding areas) with parameters
**And** wet processes (enzyme wash duration/concentration, stone wash ratio, bleach concentration) with parameters
**And** a confidence score indicating the recipe's expected accuracy

**Given** the recipe engine processes a target image
**When** the recipe is generated
**Then** the target LAB color values are displayed alongside the suggested processes

**Given** a recipe generation request
**When** the system processes it
**Then** a background job is dispatched and the result is delivered via WebSocket

**Given** the recipe engine cannot generate a confident recipe
**When** the confidence score is below threshold
**Then** the result includes a warning and suggests manual review

**Implementation Notes:**
- Creates: Recipe model (id, tenant_id, factory_id, target_image_path, target_lab_values, dry_processes, wet_processes, confidence_score, created_at)
- API: POST /api/v1/recipes, GET /api/v1/recipes/{id}
- Backend: RecipeEngine service - structured rules/lookup-based approach (not pure ML, per Architecture constraints)
- Frontend: RecipePanel displaying process parameters under features/color-lab/
- Uses: JobManager for async processing

### Story 2.4: Batch Analysis & Corrective Actions

As a **color lab technician**,
I want to **analyze a production batch and receive corrective action recommendations**,
So that **I can quickly adjust my process to fix color deviations** (FR13).

**Acceptance Criteria:**

**Given** a color lab technician with a production batch sample
**When** they submit the batch sample image for analysis against a master sample
**Then** the system compares the batch color against the master and identifies deviations per zone

**Given** a batch analysis with color deviations detected
**When** the result is returned
**Then** corrective action recommendations are provided (e.g., "increase enzyme wash duration by 10%", "reduce bleach concentration by 0.5%")
**And** each recommendation references the specific zone and deviation magnitude

**Given** a batch analysis where all zones pass
**When** the result is returned
**Then** the batch is marked as passing with no corrective actions needed

**Given** a batch analysis request
**When** processed
**Then** results are delivered via background job pattern with WebSocket notification

**Implementation Notes:**
- Extends: ColorAnalysisService with batch analysis and corrective action logic
- API: POST /api/v1/comparisons/batch_analysis
- Backend: Corrective action engine maps Delta E deviations to process adjustments (domain knowledge-based, validated with real technicians per PRD risk)
- Frontend: Batch analysis view with corrective action cards under features/color-lab/

### Story 2.5: Color Lab History & Statistics

As a **color lab technician**,
I want to **view my complete comparison history, recipe history, and color lab statistics**,
So that **I can track performance, review past results, and demonstrate quality trends** (FR14, FR15, FR16).

**Acceptance Criteria:**

**Given** a color lab technician
**When** they navigate to the comparison history page
**Then** they see a chronological list of all shade comparisons with master sample name, date, overall result (PASS/FAIL/WARNING), and Delta E values
**And** the list supports pagination

**Given** a color lab technician
**When** they navigate to the recipe history page
**Then** they see all generated recipes with target color thumbnails, confidence scores, and creation dates
**And** they can click any recipe to view full process details

**Given** a color lab technician or manager
**When** they view the color lab statistics panel
**Then** they see total checks performed, overall pass rate, checks today, and trend data

**Given** a factory-scoped user
**When** they view history and statistics
**Then** data is filtered to their assigned factory

**Given** a company-level user
**When** they view color lab statistics
**Then** they see aggregated data across all factories

**Implementation Notes:**
- API: GET /api/v1/comparisons (with pagination, filtering), GET /api/v1/recipes (with pagination), GET /api/v1/color_lab/statistics
- Frontend: Color comparison history list, recipe history list, statistics panel under features/color-lab/
- Pagination format: { items: [], total, page, limit }
- Statistics endpoint aggregates from comparison and recipe tables

## Epic 3: Quality Control & Defect Detection

QC inspectors can upload fabric images for AI-powered defect detection across 18+ types, receive quality scores with bounding boxes and severity ratings, view inspection history and trends, and trigger critical alerts for severe defects.

### Story 3.1: Fabric Image Upload & Defect Detection

As a **QC inspector**,
I want to **upload a fabric image and receive AI-powered defect detection results**,
So that **I can identify fabric defects faster and more accurately than manual inspection** (FR17, FR18, FR19).

**Acceptance Criteria:**

**Given** an authenticated QC inspector
**When** they upload a fabric image (JPEG/PNG)
**Then** the image is stored via StorageBackend at /{tenant_id}/quality_control/{filename}
**And** a background job is dispatched for defect detection and a job ID is returned immediately

**Given** a defect detection job completes
**When** the result is delivered via WebSocket
**Then** detected defects are classified across 6 categories (structural, stains, color, weaving, finishing, stitching) and 18+ defect types
**And** each defect includes a bounding box location, severity level (low/medium/high), and repairability status

**Given** a completed inspection
**When** the inspector views the result
**Then** the original image is displayed with bounding box overlays highlighting each detected defect
**And** a defect list shows type, category, severity, and repairability for each finding

**Given** no defects are detected
**When** the result is returned
**Then** the image is marked as clean with zero defects found

**Given** the defect detection ML service is temporarily unavailable
**When** an inspector uploads an image
**Then** they receive a SERVICE_UNAVAILABLE message
**And** the platform remains accessible for viewing past inspections (NFR19)

**Implementation Notes:**
- Creates: Inspection model (id, tenant_id, factory_id, image_path, status, created_at), Defect model (id, inspection_id, defect_type, category, bounding_box, severity, repairable, confidence)
- API: POST /api/v1/inspections/analyze, GET /api/v1/inspections/{id}
- Backend: DefectDetectionService wrapping YOLOv8 (loaded at startup per Architecture ML config)
- Frontend: Image upload with DefectOverlay component under features/quality-control/
- Uses: JobManager + WebSocket, StorageBackend, MLModelManager

### Story 3.2: Quality Scoring & Pass/Fail Decision

As a **QC inspector**,
I want to **receive a quality score and pass/fail decision for each inspection**,
So that **I have a clear, objective assessment of fabric quality** (FR20, FR21).

**Acceptance Criteria:**

**Given** a completed defect detection analysis
**When** the quality score is calculated
**Then** a score from 0-100 is generated based on defect count, severity, and type weighting
**And** a pass/fail decision is determined based on the score threshold

**Given** a quality score result
**When** the inspector views it
**Then** the score is prominently displayed with the pass/fail status
**And** a breakdown shows how defect findings contributed to the score

**Given** defects are detected in an inspection
**When** the system generates recommendations
**Then** actionable recommendations are provided based on the specific defect types found (e.g., "structural tears suggest loom maintenance needed", "oil stains indicate machine lubrication issue")

**Given** a passing inspection
**When** the result is displayed
**Then** a clear PASS indicator is shown with the quality score

**Given** a failing inspection
**When** the result is displayed
**Then** a clear FAIL indicator is shown with the quality score and primary failure reasons

**Implementation Notes:**
- Extends: Inspection model with quality_score, pass_fail_status, recommendations fields
- Backend: Quality scoring algorithm in DefectDetectionService (weighted by severity and category)
- Recommendation engine maps defect patterns to actionable suggestions
- Score calculation runs as part of the defect detection job (no separate job needed)

### Story 3.3: Inspection History & Filtering

As a **QC inspector**,
I want to **view my complete inspection history with filtering by date, result, and defect type**,
So that **I can track my work, review past findings, and identify patterns** (FR22).

**Acceptance Criteria:**

**Given** a QC inspector
**When** they navigate to the inspection history page
**Then** they see a chronological list of all inspections with date, quality score, pass/fail status, and defect count

**Given** the inspection history list
**When** the inspector applies a date range filter
**Then** only inspections within that range are displayed

**Given** the inspection history list
**When** the inspector filters by result (pass/fail)
**Then** only inspections matching that result are shown

**Given** the inspection history list
**When** the inspector filters by defect type (e.g., "stain - oil", "structural - tear")
**Then** only inspections containing that defect type are shown

**Given** the inspection history
**When** the inspector clicks on a specific inspection
**Then** they see the full detail view with image, bounding boxes, defect list, quality score, and recommendations

**Given** a factory-scoped inspector
**When** they view history
**Then** only inspections from their factory are shown

**Implementation Notes:**
- API: GET /api/v1/inspections (with query params: dateFrom, dateTo, status, defectType, page, limit)
- Frontend: InspectionHistory list with filter controls, InspectionDetailPage under features/quality-control/
- Pagination: { items: [], total, page, limit }

### Story 3.4: Defect Statistics & Trends

As a **quality manager or supervisor**,
I want to **view aggregated defect statistics and trends**,
So that **I can identify systemic quality issues and track improvement over time** (FR23).

**Acceptance Criteria:**

**Given** a user with QC module access
**When** they navigate to the defect statistics page
**Then** they see aggregated statistics: total inspections, pass rate, most common defect types, average quality score

**Given** the statistics view
**When** the user selects a time range
**Then** statistics update to reflect that period

**Given** the statistics view
**When** trend data is displayed
**Then** it shows defect rates over time, DHU (Defects per Hundred Units) trending, and quality score trends

**Given** a company-level user
**When** they view statistics
**Then** they can see aggregated data across all factories or filter by specific factory

**Given** a factory-scoped user
**When** they view statistics
**Then** data is automatically filtered to their factory

**Implementation Notes:**
- API: GET /api/v1/inspections/statistics (with query params: timeRange, factoryId)
- Frontend: Statistics dashboard with charts (defect type distribution, trend lines, DHU tracking) under features/quality-control/
- Aggregation queries on Inspection and Defect tables

### Story 3.5: Critical Defect Alert Generation

As a **QC inspector**,
I want **the system to automatically generate a critical alert when high-severity defects are detected**,
So that **my supervisor is immediately notified of serious quality issues** (FR24).

**Acceptance Criteria:**

**Given** a completed defect detection analysis
**When** one or more high-severity defects are detected
**Then** the system automatically creates an alert record with severity "critical", source "quality_control", and reference to the inspection

**Given** a critical alert is generated
**When** the alert is created
**Then** a WebSocket event (alert.new) is pushed to all connected users in the tenant
**And** the alert includes the inspection ID, defect summary, and factory location

**Given** a cluster of high-severity defects in a single inspection (e.g., multiple structural tears)
**When** the alert is generated
**Then** the alert message indicates a pattern suggesting a systemic issue (e.g., "supplier loom issue")

**Given** an inspection with only low or medium severity defects
**When** the analysis completes
**Then** no critical alert is generated

**Implementation Notes:**
- Creates: Alert model (id, tenant_id, factory_id, severity, source, source_id, title, message, status, created_at) - this model will be reused by Epic 6
- Backend: Alert generation logic in DefectDetectionService triggered after quality scoring
- WebSocket: Pushes alert.new event via WebSocketManager
- Alert status defaults to "active" on creation

## Epic 4: Production Delay Prediction

Production planners can input order parameters and capacity metrics to predict completion timelines, assess risk levels, identify bottleneck factors, and run what-if scenarios.

### Story 4.1: Delay Prediction Input & Results

As a **production planner**,
I want to **input order parameters and capacity metrics to predict production timeline**,
So that **I can plan scheduling with data-driven estimates instead of gut instinct** (FR25, FR26, FR27).

**Acceptance Criteria:**

**Given** an authenticated production planner
**When** they fill in order parameters (quantity, complexity level, number of washes, colors, sizes) and capacity metrics (workforce level, machine efficiency %, fabric availability %)
**Then** a prediction job is dispatched and a job ID is returned

**Given** a prediction job completes
**When** the result is delivered
**Then** the system returns estimated completion days
**And** a confidence interval with low and high range (e.g., 31-37 days)
**And** a risk level assessment (LOW/MEDIUM/HIGH)

**Given** the prediction result
**When** the planner views it
**Then** the estimated days, confidence interval, and risk level are clearly displayed
**And** the input parameters are shown for reference

**Given** a HIGH risk prediction
**When** displayed
**Then** a visual warning indicator highlights the elevated risk

**Given** the delay prediction ML service is temporarily unavailable
**When** a planner submits a prediction request
**Then** they receive a SERVICE_UNAVAILABLE message with graceful degradation notice (NFR19)

**Implementation Notes:**
- Creates: DelayPrediction model (id, tenant_id, factory_id, input_params, estimated_days, confidence_low, confidence_high, risk_level, risk_factors, created_at)
- API: POST /api/v1/predictions, GET /api/v1/predictions/{id}
- Backend: DelayPredictionService wrapping XGBoost (lazy loading per Architecture ML config, <150ms target per NFR1)
- Frontend: PredictionForm (TanStack Form), ResultCard under features/delay-predictor/
- Uses: JobManager + WebSocket for async delivery

### Story 4.2: Risk Factor Analysis

As a **production planner**,
I want to **see specific risk factors contributing to potential delays with severity ratings**,
So that **I can take targeted corrective action on the biggest bottlenecks** (FR28).

**Acceptance Criteria:**

**Given** a completed delay prediction
**When** risk factors are analyzed
**Then** the system identifies specific contributing factors (e.g., "machine efficiency below target", "fabric availability not at 100%", "high order complexity")
**And** each factor has a severity rating indicating its impact on the delay

**Given** the risk factor results
**When** the planner views them
**Then** factors are displayed in order of severity/impact
**And** each factor shows its current value vs. the target/optimal value

**Given** a LOW risk prediction
**When** risk factors are displayed
**Then** factors are shown but with lower severity ratings indicating no critical bottlenecks

**Given** a HIGH risk prediction
**When** risk factors are displayed
**Then** the top contributing factors are visually emphasized as actionable items

**Implementation Notes:**
- Extends: DelayPrediction model risk_factors field (JSON array of { factor, current_value, target_value, severity, impact_description })
- Backend: Risk factor analysis runs as part of the prediction job in DelayPredictionService
- Frontend: RiskFactorChart component displaying factors with severity bars under features/delay-predictor/

### Story 4.3: What-If Scenario Re-Prediction

As a **production planner**,
I want to **re-run predictions with updated parameters to evaluate what-if scenarios**,
So that **I can test the impact of corrective actions before committing to them** (FR29).

**Acceptance Criteria:**

**Given** a completed prediction with its input parameters
**When** the planner clicks "re-run with changes"
**Then** the form is pre-populated with the previous parameters for easy modification

**Given** modified parameters
**When** the planner submits the updated prediction
**Then** a new prediction is generated with the updated inputs
**And** the new result is displayed alongside or replacing the previous result for comparison

**Given** multiple scenario re-runs
**When** the planner views results
**Then** they can see how changes in specific parameters affect the estimated timeline and risk level

**Given** a re-prediction request
**When** submitted
**Then** it creates a new DelayPrediction record (does not overwrite the original)

**Implementation Notes:**
- Extends: Prediction form with "re-run" action that pre-fills previous parameters
- API: Same POST /api/v1/predictions endpoint (each prediction is a new record)
- Frontend: Side-by-side or sequential comparison view in DelayPredictorPage
- Optional: Link predictions via a parent_prediction_id for tracking scenario chains

### Story 4.4: Model Performance Metrics

As a **production planner or manager**,
I want to **view model performance metrics (MAE, RMSE, R2)**,
So that **I can understand how reliable the predictions are** (FR30).

**Acceptance Criteria:**

**Given** a user with delay predictor access
**When** they navigate to the model performance section
**Then** they see current model metrics: MAE (Mean Absolute Error), RMSE (Root Mean Squared Error), and R2 (coefficient of determination)

**Given** the model performance metrics
**When** displayed
**Then** each metric includes a plain-language explanation of what it means (e.g., "MAE of 2.5 means predictions are off by ~2.5 days on average")

**Given** the model metrics page
**When** viewed
**Then** the metrics reflect the model's current training state and are clearly labeled with the last evaluation date

**Implementation Notes:**
- API: GET /api/v1/predictions/model_metrics
- Backend: Model metrics stored in config or computed from validation dataset at model load time
- Frontend: Model performance panel with metric cards and explanations under features/delay-predictor/
- Note: For MVP, metrics may be static from model training; live recalculation deferred to post-MVP

## Epic 5: Dashboard & Operational Visibility

All users can view a unified dashboard with cross-module metrics, production efficiency trends, quality/color/delay summaries, active alerts, and navigate directly to any module.

### Story 5.1: Unified Dashboard Layout & Module Navigation

As a **platform user**,
I want to **view a unified dashboard and navigate directly to any feature module**,
So that **I have a single entry point to the entire platform** (FR31, FR36).

**Acceptance Criteria:**

**Given** an authenticated user
**When** they land on the dashboard page
**Then** they see a unified layout with summary cards for each platform module (Color Lab, Quality Control, Delay Predictor, Alerts)
**And** the dashboard loads within 2 seconds (NFR3)

**Given** the dashboard
**When** the user clicks on any module summary card or quick-access link
**Then** they are navigated directly to that module's main page

**Given** a user with restricted module permissions
**When** they view the dashboard
**Then** only modules they have access to are displayed as navigable cards

**Given** an authenticated user
**When** new data events occur (via WebSocket dashboard.refresh)
**Then** the dashboard metrics update automatically without page reload

**Implementation Notes:**
- API: GET /api/v1/dashboard/metrics (aggregated response with all module summaries)
- Frontend: DashboardPage with MetricsGrid, QuickAccess cards under features/dashboard/
- WebSocket: dashboard.refresh events trigger TanStack Query invalidation for auto-refresh
- Dashboard aggregation response time <300ms (NFR1)

### Story 5.2: Production Efficiency Charts

As a **factory supervisor or manager**,
I want to **view production efficiency data with configurable time ranges**,
So that **I can monitor operational performance trends over time** (FR32).

**Acceptance Criteria:**

**Given** the dashboard
**When** the user views the production efficiency section
**Then** an efficiency chart displays production output over time

**Given** the efficiency chart
**When** the user selects a time range (7 days, 30 days, 3 months)
**Then** the chart updates to show data for the selected period

**Given** a factory-scoped user
**When** they view efficiency data
**Then** the chart shows data for their assigned factory only

**Given** a company-level user
**When** they view efficiency data
**Then** they see aggregated data across all factories with the option to filter by factory

**Implementation Notes:**
- API: GET /api/v1/dashboard/efficiency (with query param: timeRange=7d|30d|3m, factoryId)
- Frontend: EfficiencyChart component with time range selector under features/dashboard/
- Data sourced from production and inspection records

### Story 5.3: Quality Control & Color Lab Dashboard Summaries

As a **supervisor or manager**,
I want to **see quality control and color lab summaries on the dashboard**,
So that **I can monitor quality and color performance at a glance** (FR33, FR34).

**Acceptance Criteria:**

**Given** the dashboard
**When** the quality control summary card is displayed
**Then** it shows: pass rate percentage, total inspections count, and total defects found for the current period

**Given** the dashboard
**When** the color lab summary card is displayed
**Then** it shows: checks performed today, overall pass rate for today

**Given** a factory-scoped user
**When** they view summaries
**Then** data reflects only their factory

**Given** a company-level user
**When** they view summaries
**Then** data is aggregated across all factories

**Given** new inspections or color checks complete
**When** the dashboard receives a refresh event
**Then** the summary cards update with the latest counts and rates

**Implementation Notes:**
- Extends: GET /api/v1/dashboard/metrics response to include qcSummary and colorLabSummary sections
- Backend: DashboardAggregationService queries Inspection and ColorComparison tables
- Frontend: QC summary card and Color Lab summary card in MetricsGrid

### Story 5.4: Active Delays & Alerts Dashboard Summaries

As a **supervisor or manager**,
I want to **see active delays and active alerts on the dashboard**,
So that **I can immediately identify issues requiring attention** (FR35, FR37).

**Acceptance Criteria:**

**Given** the dashboard
**When** the active delays section is displayed
**Then** it shows the count of active delay predictions with HIGH risk and total affected units

**Given** the dashboard
**When** the active alerts section is displayed
**Then** it shows active alerts with severity indicators (critical in red, warning in yellow, info in blue)
**And** the most recent alerts are listed with source and timestamp

**Given** active critical alerts
**When** displayed on the dashboard
**Then** they are visually prominent with a count badge

**Given** no active delays or alerts
**When** the dashboard is viewed
**Then** the sections show a clean state indicating no current issues

**Given** a new alert is created
**When** the WebSocket pushes alert.new
**Then** the alert summary on the dashboard updates in real-time

**Implementation Notes:**
- Extends: GET /api/v1/dashboard/metrics response to include activeDelays and activeAlerts sections
- Backend: DashboardAggregationService queries DelayPrediction (high risk, recent) and Alert (active status) tables
- Frontend: Active delays card and alerts summary with severity badges in MetricsGrid

## Epic 6: Alert Management & Notifications

Users can view, acknowledge, and resolve alerts from all platform modules with severity classification, source attribution, lifecycle tracking, and browsable history.

### Story 6.1: Cross-Module Alert Generation

As a **platform user**,
I want **the system to automatically generate alerts from production, quality, color, and delay events**,
So that **important events across all modules are captured in a unified alert system** (FR38, FR39).

**Acceptance Criteria:**

**Given** a quality control inspection with high-severity defects
**When** the inspection completes
**Then** a critical alert is generated with source "quality_control" (already implemented in Story 3.5)

**Given** a color lab comparison with FAIL status
**When** the comparison completes
**Then** a warning alert is generated with source "color_lab" and reference to the comparison

**Given** a delay prediction with HIGH risk level
**When** the prediction completes
**Then** a warning alert is generated with source "delay_predictor" and reference to the prediction

**Given** any alert generated by the system
**When** created
**Then** it has a severity level (critical, warning, info), source module attribution, source reference ID, title, and message
**And** a WebSocket event (alert.new) is pushed to all connected users in the tenant

**Given** the alert generation logic
**When** an event does not meet alert thresholds (e.g., all zones pass, low risk prediction)
**Then** no alert is generated

**Implementation Notes:**
- Extends: ColorAnalysisService to generate warning alerts on FAIL comparisons
- Extends: DelayPredictionService to generate warning alerts on HIGH risk predictions
- Backend: AlertGenerator utility used by domain services to create alerts consistently
- Reuses: Alert model from Story 3.5 (id, tenant_id, factory_id, severity, source, source_id, title, message, status, created_at)
- WebSocket: alert.new event pushed on every new alert

### Story 6.2: Alert Viewing & Lifecycle Management

As a **supervisor or manager**,
I want to **view, acknowledge, and resolve alerts**,
So that **I can track my response to issues and maintain an organized workflow** (FR40, FR42).

**Acceptance Criteria:**

**Given** an authenticated user with alerts access
**When** they navigate to the alerts page
**Then** they see a list of active alerts sorted by severity (critical first) and recency

**Given** an active alert
**When** the user clicks "acknowledge"
**Then** the alert status changes from "active" to "acknowledged"
**And** a WebSocket event (alert.updated) is pushed to the tenant
**And** the acknowledging user and timestamp are recorded

**Given** an acknowledged alert
**When** the user clicks "resolve"
**Then** the alert status changes from "acknowledged" to "resolved"
**And** a WebSocket event (alert.updated) is pushed to the tenant
**And** the resolving user and timestamp are recorded

**Given** an alert with source attribution
**When** the user views the alert detail
**Then** they can see the source module, click through to the source record (inspection, comparison, or prediction), and view the full context

**Given** alert status changes
**When** they occur
**Then** the alerts list and dashboard alert summary update in real-time via WebSocket

**Implementation Notes:**
- Extends: Alert model with acknowledged_by, acknowledged_at, resolved_by, resolved_at fields
- API: GET /api/v1/alerts (active alerts), PATCH /api/v1/alerts/{id}/acknowledge, PATCH /api/v1/alerts/{id}/resolve
- Frontend: AlertsPage with AlertCard, AlertTimeline, status action buttons under features/alerts/
- WebSocket: alert.updated events trigger TanStack Query invalidation

### Story 6.3: Alert History & Browsing

As a **supervisor or manager**,
I want to **browse alert history with pagination**,
So that **I can review past issues, track response patterns, and prepare reports** (FR41).

**Acceptance Criteria:**

**Given** a user on the alerts page
**When** they switch to the "history" view
**Then** they see all alerts (active, acknowledged, and resolved) in reverse chronological order with pagination

**Given** the alert history list
**When** paginated
**Then** results follow the standard format: { items: [], total, page, limit }

**Given** the alert history
**When** the user views a resolved alert
**Then** they see the full lifecycle: created timestamp, acknowledged by/at, resolved by/at, and source details

**Given** a factory-scoped user
**When** they browse alert history
**Then** only alerts from their factory are shown

**Given** a company-level user
**When** they browse alert history
**Then** they see alerts across all factories with the ability to identify which factory each alert originated from

**Implementation Notes:**
- API: GET /api/v1/alerts/history (with query params: page, limit, severity, source, status)
- Frontend: Alert history tab with pagination controls, filter by severity/source/status under features/alerts/
- AlertBadge component shows severity color coding consistently
