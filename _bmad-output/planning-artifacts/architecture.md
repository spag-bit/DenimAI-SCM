---
stepsCompleted:
  - step-01-init.md
  - step-02-context.md
  - step-03-starter.md
  - step-04-decisions.md
  - step-05-patterns.md
  - step-06-structure.md
  - step-07-validation.md
  - step-08-complete.md
inputDocuments:
  - prd.md
  - ux-design-specification.md
  - ux-design-directions.html
workflowType: 'architecture'
project_name: 'Sample'
user_name: 'Master'
date: '2026-02-08'
lastStep: 8
status: 'complete'
completedAt: '2026-02-08'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**

48 functional requirements across 7 domains. The system is a multi-module platform where each module has distinct technical characteristics:

| Module | FR Count | Architectural Character |
|---|---|---|
| Authentication & Access Control | 6 | Session management, RBAC, tenant-scoped authorization |
| Color Lab & Shade Management | 10 | Image processing, LAB color extraction, CIEDE2000 calculations, recipe generation |
| Quality Control & Defect Detection | 8 | Computer vision inference (YOLOv8), bounding box detection, quality scoring |
| Production Delay Prediction | 6 | ML prediction (XGBoost), parameter-based input, confidence intervals |
| Dashboard & Analytics | 7 | Data aggregation across modules, configurable time ranges, real-time metrics |
| Alert Management | 5 | Cross-module event generation, severity classification, lifecycle tracking |
| User & Tenant Management | 6 | Multi-tenant CRUD, RBAC configuration, factory-scoped user management |

**Non-Functional Requirements:**

- **Performance:** API response times range from 150ms (delay prediction) to 800ms (defect detection). Image processing must complete within 3 seconds. Dashboard loads within 2 seconds. 50 concurrent users per tenant.
- **Security:** TLS 1.2+, encryption at rest, JWT with 8-hour session / 30-day refresh, bcrypt password hashing, rate-limited login (5 attempts/5 min), tenant-scoped storage, audit logging.
- **Scalability:** 20 tenants × 5 factories each at initial deployment. 100,000 images/tenant/year. ML model serving scales independently of application layer.
- **Reliability:** 99.5% uptime during factory hours (6 AM - 10 PM). Graceful degradation when ML services are unavailable. Daily backups with 30-day retention. Zero data loss on failure.

**Scale & Complexity:**

- Primary domain: Full-stack SaaS with ML inference services
- Complexity level: Medium-High
- Estimated architectural components: 8-10 (Auth service, API layer, Frontend SPA, Image storage, Color ML service, Defect ML service, Delay ML service, Database, Alert/event system, Dashboard aggregation)

### Technical Constraints & Dependencies

- MVP is standalone — no external integrations (ERP, IoT, spectrophotometers deferred to Phase 3)
- No denim-specific YOLOv8 training data exists — must start with pre-trained general fabric defect model and build data collection into MVP
- Recipe generation relies on domain knowledge, not pure ML — requires structured rules or lookup-based approach validated with real color lab technicians
- Image upload via standard HTTP (JPEG, PNG) from any camera-equipped device
- Factory floor conditions: variable lighting, potentially limited connectivity
- Tenant isolation enforced at database query layer (tenant ID on all records)
- JWT-based auth with tenant and role claims

### Cross-Cutting Concerns Identified

- **Tenant isolation** — Every resource, query, and API endpoint must enforce tenant scoping. This is the single most pervasive architectural concern.
- **Authentication & Authorization** — JWT with tenant/role claims flows through every request. RBAC is per-module, per-factory configurable.
- **Image pipeline** — Upload, tenant-scoped storage, and ML processing is shared across Color Lab and QC modules with different model backends.
- **ML model serving** — Three distinct models with different inference characteristics. Must be independently scalable and support graceful degradation.
- **Alert generation** — Multiple modules generate alerts (QC, production, color, delays). Unified alert system must handle cross-module event routing.
- **Audit logging** — Authentication events and administrative actions must be logged across all modules.
- **Graceful degradation** — Platform must remain functional for history/dashboard viewing when ML services are temporarily unavailable.

## Starter Template Evaluation

### Technical Preferences

- **Languages:** Python (backend), TypeScript (frontend)
- **Frontend:** React (advanced proficiency)
- **Backend:** FastAPI (advanced proficiency)
- **Database:** PostgreSQL
- **ML Serving:** Embedded in FastAPI backend
- **Deployment:** Docker containers, cloud provider TBD
- **Experience Level:** Advanced in React and Python

### Primary Technology Domain

Full-stack SaaS web application with embedded ML inference — React SPA frontend + FastAPI backend + PostgreSQL database, containerized with Docker.

### Starter Options Considered

| Option | Starter | Pros | Cons |
|---|---|---|---|
| 1 | Official Full-Stack FastAPI Template | Exact stack match, auth built-in, Docker/CI included, actively maintained by FastAPI creator | Uses SQLModel/TanStack Router (minor preference deviations) |
| 2 | Custom Scaffold (Vite + FastAPI) | Full library control | Rebuilds auth/Docker/CI from scratch |
| 3 | Minimal FastAPI + Separate Frontend | Lighter, less opinionated | No frontend integration, more assembly |

### Selected Starter: Official Full-Stack FastAPI Template

**Rationale for Selection:**

The official template provides the exact tech stack (FastAPI + React + PostgreSQL + Docker) with production-ready auth, JWT, user management, and CI/CD — directly satisfying PRD requirements FR1-FR6 and FR43-FR48 out of the box. For an advanced developer, the SQLModel and TanStack Router choices are low-friction adaptations. The time saved on infrastructure scaffolding is better invested in domain-specific ML integration and multi-tenant architecture.

**Repository:** https://github.com/fastapi/full-stack-fastapi-template

**Architectural Decisions Provided by Starter:**

**Language & Runtime:**
- Backend: Python 3.12+ with FastAPI
- Frontend: TypeScript with React 19+ and Vite
- ORM: SQLModel (SQLAlchemy 2.0 underneath) with Alembic migrations

**Styling Solution:**
- Tailwind CSS 4.x with shadcn/ui component library

**Build Tooling:**
- Vite for frontend bundling and HMR
- Docker Compose for full-stack development and production
- Traefik reverse proxy for production routing

**Testing Framework:**
- Pytest for backend unit/integration tests
- Playwright for end-to-end tests

**Code Organization:**
- Monorepo: `/backend` (FastAPI) + `/frontend` (React) in single repository
- SQLModel models with Alembic migration management
- Pydantic schemas for API validation
- Auto-generated typed frontend API client from OpenAPI spec

**Development Experience:**
- Hot reloading on both frontend and backend
- Docker Compose for consistent local development environment
- GitHub Actions CI/CD pipeline included
- Auto-generated API client ensures frontend/backend type safety

**Note:** Project initialization from this template should be the first implementation story. ML model integration, multi-tenant architecture, and domain modules will be layered on top of this foundation.

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
- Multi-tenant isolation strategy (shared DB, tenant_id)
- Authentication extension (JWT + DB lookup for RBAC)
- ML inference pattern (background tasks + WebSocket notifications)
- API versioning (`/api/v1/`)

**Important Decisions (Shape Architecture):**
- Image storage abstraction (local filesystem, S3-ready interface)
- WebSocket real-time channel (job status, alerts, dashboard updates)
- Job tracking system (jobs table + status lifecycle)
- ML model loading configuration

**Deferred Decisions (Post-MVP):**
- Cloud provider selection
- Redis caching layer
- S3 migration for image storage
- APM/metrics tooling (Prometheus, Datadog, etc.)
- Celery/ARQ for distributed task processing

### Data Architecture

| Decision | Choice | Rationale |
|---|---|---|
| Multi-tenant strategy | Shared DB, `tenant_id` column on all tables | Aligns with PRD spec, simple migrations, sufficient isolation for 20 tenants |
| Image/file storage | Local filesystem (Docker volume) behind storage abstraction interface | Simple for MVP; abstraction layer enables S3/MinIO swap via config change |
| Caching | None for MVP; cache interface pattern for future Redis | Avoids premature infrastructure; interface ensures clean Redis integration later |
| ORM | SQLModel (SQLAlchemy 2.0) with Alembic | Provided by starter template |
| Database | PostgreSQL | User preference, provided by starter |

**Storage Abstraction Interface:**
- `StorageBackend` abstract class with `save()`, `get()`, `delete()`, `get_url()` methods
- `LocalStorageBackend` implementation for MVP
- `S3StorageBackend` implementation ready for future swap
- Tenant-scoped paths: `/{tenant_id}/{module}/{filename}`

**Job Tracking System (required by background task pattern):**
- `jobs` table: `id`, `tenant_id`, `type` (defect_detection/color_analysis/delay_prediction), `status` (pending/processing/completed/failed), `input_params`, `result`, `error`, `created_at`, `completed_at`
- `GET /api/v1/jobs/{job_id}` polling endpoint (fallback if WebSocket disconnects)
- Job completion pushed via WebSocket channel

### Authentication & Security

| Decision | Choice | Rationale |
|---|---|---|
| Auth base | JWT (starter template) extended with tenant context | Starter provides JWT + password hashing + email recovery |
| RBAC resolution | JWT carries `user_id` + `tenant_id`; role/permissions resolved from DB per request | Flexible — permission changes take effect immediately without token refresh |
| Rate limiting | In-memory FastAPI middleware | Sufficient for single-instance MVP; 5 attempts/5 min per PRD |
| Audit logging | Dual: critical events to `audit_log` DB table + structured JSON to stdout | In-app queryable audit trail + operational logs for future aggregation |
| Password hashing | bcrypt (starter default) | PRD requirement, industry standard |

**RBAC Flow:**
1. Request arrives with JWT → extract `user_id`, `tenant_id`
2. Dependency injection resolves user's role and permissions from DB
3. Route-level permission checks via FastAPI `Depends()` decorators
4. All queries automatically scoped by `tenant_id`

### API & Communication Patterns

| Decision | Choice | Rationale |
|---|---|---|
| API versioning | URL prefix: `/api/v1/...` | Explicit, standard for B2B SaaS, easy to evolve |
| Error handling | Structured JSON: `{ "detail", "code", "field" }` | Consistent shape for frontend form validation and toast messages |
| Image upload | Direct multipart upload to API | Simple single-request flow; local filesystem MVP |
| ML inference | Background task pattern | Upload returns job ID immediately; ML runs async; result delivered via WebSocket |
| Real-time channel | WebSocket (`/ws`) | Serves job completion, alert notifications, and dashboard updates through one channel |

**WebSocket Architecture:**
- Single authenticated WebSocket endpoint: `/ws`
- Tenant-scoped channels — users only receive events for their tenant
- Event types: `job.completed`, `job.failed`, `alert.new`, `alert.updated`, `dashboard.refresh`
- In-memory pub/sub for MVP; Redis Pub/Sub adapter for future multi-instance scaling
- Frontend reconnection logic with exponential backoff

### Frontend Architecture

| Decision | Choice | Rationale |
|---|---|---|
| Server state | TanStack Query (starter) | API data fetching, caching, invalidation |
| Client state | Zustand | Lightweight UI state (sidebar, filters, modals) alongside TanStack Query |
| Forms | TanStack Form | Consistent TanStack ecosystem (Query + Router + Form) |
| Real-time updates | WebSocket client + TanStack Query invalidation | WebSocket events trigger query invalidation for automatic UI refresh |
| Styling | Tailwind CSS 4.x + shadcn/ui (starter) | Provided by starter template |
| Routing | TanStack Router (starter) | Type-safe routing, provided by starter |

**Frontend State Architecture:**
- TanStack Query: all server data (inspections, samples, predictions, alerts, dashboard metrics)
- Zustand stores: UI-only state (layout, filters, active selections, WebSocket connection status)
- TanStack Form: form state for delay predictor inputs, user management, settings
- WebSocket events → invalidate relevant TanStack Query keys → automatic re-fetch and UI update

### Infrastructure & Deployment

| Decision | Choice | Rationale |
|---|---|---|
| Containerization | Docker Compose (starter) | Dev and production environments |
| Cloud provider | Deferred | Docker portability; decide at deployment time |
| Monitoring | Basic health check endpoint + structured JSON logging | `/api/v1/health` for container probes; stdout logs for future aggregation |
| ML model loading | Configurable per model | Each model declares startup vs. lazy loading in app config |
| CI/CD | GitHub Actions (starter) | Provided by starter template |
| Reverse proxy | Traefik (starter) | Provided by starter; automatic HTTPS in production |

**ML Model Loading Config Example:**
```yaml
ml_models:
  defect_detection:
    load_strategy: startup  # YOLOv8 — heavy, load once
    model_path: models/yolov8_fabric.pt
  color_analysis:
    load_strategy: lazy     # Lightweight LAB computation
    model_path: null        # Pure algorithmic, no model file
  delay_prediction:
    load_strategy: lazy     # XGBoost — small model
    model_path: models/xgboost_delay.json
```

### Decision Impact Analysis

**Implementation Sequence:**
1. Starter template initialization (all starter decisions established)
2. Multi-tenant data model (tenant_id on all tables, query scoping)
3. RBAC extension (JWT + DB permission resolution)
4. Storage abstraction layer (local filesystem backend)
5. Job tracking system (jobs table, background task runner)
6. WebSocket infrastructure (auth, channels, pub/sub)
7. ML model loading framework (configurable per model)
8. Domain modules (Color Lab, QC, Delay Predictor, Dashboard, Alerts)

**Cross-Component Dependencies:**
- WebSocket + Job tracking: WebSocket pushes job completion events
- WebSocket + Alerts: WebSocket pushes new alert notifications
- RBAC + all modules: Every route uses tenant-scoped permission checking
- Storage abstraction + Color Lab + QC: Both modules use the same storage interface for images
- ML model framework + Job tracking: Background tasks invoke ML services and update job status

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined

**Critical Conflict Points Identified:** 7 naming areas, 3 structural areas, 3 format areas, 2 communication areas, 2 process areas — all resolved below.

### Naming Patterns

**Database Naming Conventions:**
- Tables: `snake_case`, plural — `master_samples`, `production_lines`, `audit_logs`
- Columns: `snake_case` — `tenant_id`, `created_at`, `delta_e_value`, `quality_score`
- Indexes: `ix_{table}_{column}` — `ix_inspections_tenant_id`
- Foreign keys: `{table}_{column}_fkey` — `master_samples_tenant_id_fkey`
- Primary keys: `id` (UUID) on all tables

**API Naming Conventions:**
- Endpoints: `snake_case`, plural nouns — `/api/v1/master_samples`, `/api/v1/inspections`
- Route params: `{id}` format — `/api/v1/inspections/{id}`
- Query params: `camelCase` — `?defectType=stain&severity=high`
- JSON fields: **camelCase** — `qualityScore`, `tenantId`, `createdAt`
- Backend uses Pydantic `alias_generator = to_camel` to transform `snake_case` Python fields to `camelCase` JSON output

**Python Code Naming:**
- Functions: `snake_case` — `detect_defects()`, `compare_shades()`
- Classes: `PascalCase` — `DefectDetectionService`, `MasterSample`
- Variables: `snake_case` — `tenant_id`, `quality_score`
- Constants: `UPPER_SNAKE_CASE` — `MAX_IMAGE_SIZE`, `DEFAULT_CONFIDENCE_THRESHOLD`
- Module files: `snake_case` — `defect_service.py`, `color_models.py`

**TypeScript/React Code Naming:**
- Components: `PascalCase` — `InspectionCard`, `ColorLabPanel`, `DashboardPage`
- Component files: `PascalCase.tsx` — `InspectionCard.tsx`, `DashboardPage.tsx`
- Functions/variables: `camelCase` — `fetchInspections()`, `tenantId`
- Hooks: `use` prefix, `camelCase` — `useInspections()`, `useColorLabStats()`
- Zustand stores: `use` prefix — `useLayoutStore`, `useAuthStore`
- Type/Interface: `PascalCase` — `Inspection`, `MasterSample`, `DelayPrediction`
- Constants: `UPPER_SNAKE_CASE` — `WS_RECONNECT_INTERVAL`, `MAX_UPLOAD_SIZE`

**WebSocket Event Naming:**
- Dot-separated lowercase — `job.completed`, `job.failed`, `alert.new`, `alert.updated`, `dashboard.refresh`

### Structure Patterns

**Backend Organization — By Feature/Module:**
```
backend/app/
├── core/                    # Cross-cutting: auth, config, db, deps, security
│   ├── config.py
│   ├── db.py
│   ├── deps.py              # FastAPI dependencies (get_current_user, get_tenant)
│   └── security.py
├── modules/
│   ├── auth/                # Authentication routes, schemas
│   ├── users/               # User management
│   ├── color_lab/           # Color Lab domain
│   │   ├── routes.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── quality_control/     # QC domain
│   ├── delay_predictor/     # Delay prediction domain
│   ├── dashboard/           # Dashboard aggregation
│   ├── alerts/              # Alert management
│   └── production_lines/    # Production line management
├── services/                # Shared services
│   ├── storage.py           # StorageBackend abstraction
│   ├── ml_manager.py        # ML model loading/management
│   ├── job_manager.py       # Background job tracking
│   ├── ws_manager.py        # WebSocket connection manager
│   └── audit.py             # Audit logging service
├── models/                  # Shared/base SQLModel models
│   └── base.py              # TenantModel base class with tenant_id
└── main.py
```

**Frontend Organization — By Feature:**
```
frontend/src/
├── features/
│   ├── auth/                # Login, registration, password reset
│   │   ├── components/
│   │   ├── hooks/
│   │   └── pages/
│   ├── color-lab/           # Color Lab module
│   │   ├── components/      # ColorComparisonCard, RecipePanel, etc.
│   │   ├── hooks/           # useColorComparison, useMasterSamples
│   │   └── pages/           # ColorLabPage, MasterSamplePage
│   ├── quality-control/     # QC module
│   ├── delay-predictor/     # Delay prediction module
│   ├── dashboard/           # Dashboard module
│   ├── alerts/              # Alert management
│   ├── production-lines/    # Production lines
│   └── admin/               # User/tenant management
├── components/              # Shared UI components (Layout, Sidebar, etc.)
├── hooks/                   # Shared hooks (useWebSocket, useAuth)
├── stores/                  # Zustand stores
├── lib/                     # Utilities, API client config
└── routes/                  # TanStack Router route definitions
```

**Test Organization — Separate Directory:**
```
# Backend tests mirror app structure
tests/
├── modules/
│   ├── color_lab/
│   │   ├── test_routes.py
│   │   └── test_service.py
│   ├── quality_control/
│   └── ...
├── services/
│   ├── test_storage.py
│   └── test_ml_manager.py
├── conftest.py              # Shared fixtures (test DB, test tenant, auth headers)
└── factories.py             # Test data factories

# Frontend tests mirror src structure
frontend/tests/
├── features/
│   ├── color-lab/
│   └── ...
├── e2e/                     # Playwright E2E tests
└── setup.ts
```

### Format Patterns

**API Response Format — Direct Response:**
```json
// Success — return data directly
// GET /api/v1/inspections/abc-123
{ "id": "abc-123", "qualityScore": 85, "status": "pass", "defectsFound": 3 }

// List — return array with pagination
// GET /api/v1/inspections?page=1&limit=20
{ "items": [], "total": 142, "page": 1, "limit": 20 }

// Create — return created resource
// POST /api/v1/master_samples
{ "id": "new-id", "styleCode": "VW-001", "createdAt": "2026-02-08T14:30:00Z" }

// Background job — return job reference
// POST /api/v1/inspections/analyze
{ "jobId": "job-456", "status": "pending" }
```

**Error Response Format — Structured:**
```json
// Validation error
{ "detail": "Image file size exceeds 10MB limit", "code": "VALIDATION_ERROR", "field": "image" }

// Not found
{ "detail": "Inspection not found", "code": "NOT_FOUND" }

// Permission denied
{ "detail": "Insufficient permissions for Color Lab module", "code": "PERMISSION_DENIED" }

// ML service unavailable (graceful degradation)
{ "detail": "Defect detection service temporarily unavailable", "code": "SERVICE_UNAVAILABLE" }
```

**Date/Time Format:**
- All dates in API: ISO 8601 with timezone — `"2026-02-08T14:30:00Z"`
- Backend: Python `datetime` with UTC timezone, serialized via Pydantic
- Frontend: Parse with native `Date` or `date-fns`; display in user's local timezone

### Communication Patterns

**WebSocket Event Structure:**
```json
{
  "type": "job.completed",
  "payload": {
    "jobId": "job-456",
    "jobType": "defect_detection",
    "result": {}
  },
  "timestamp": "2026-02-08T14:30:00Z"
}
```

**Zustand Store Pattern:**
```typescript
// Consistent store shape across all Zustand stores
interface LayoutStore {
  sidebarOpen: boolean;
  toggleSidebar: () => void;
}

const useLayoutStore = create<LayoutStore>((set) => ({
  sidebarOpen: true,
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
}));
```

### Process Patterns

**Error Handling:**
- Backend: Custom exception classes per error type → FastAPI exception handlers → structured JSON response
- Frontend: Per-route error boundaries catch component errors. TanStack Query `onError` handles API errors. Toast notifications for user-facing errors.
- ML service errors: Catch at service layer, return `SERVICE_UNAVAILABLE` code, frontend shows graceful degradation message

**Loading State Pattern:**
- Use TanStack Query states directly: `isPending`, `isError`, `isSuccess`
- No custom loading wrapper — keep it native to the library
- Skeleton components for initial page loads
- Inline spinners for mutations and job polling

### Enforcement Guidelines

**All AI Agents MUST:**
- Use `camelCase` for all JSON/API fields (never `snake_case` in API responses)
- Place new domain code in the `modules/` (backend) or `features/` (frontend) directory following the established structure
- Include `tenant_id` on every new database table via `TenantModel` base class
- Write tests in the separate `tests/` directory mirroring the source structure
- Use the structured error response format for all error cases
- Use ISO 8601 for all date/time fields in API responses
- Follow the WebSocket event structure for all new event types

**Pattern Enforcement:**
- Pydantic `alias_generator` ensures camelCase output automatically
- `TenantModel` base class enforces `tenant_id` on all domain models
- Linting rules (ruff for Python, ESLint for TypeScript) enforce naming conventions
- PR review checklist includes pattern compliance verification

## Project Structure & Boundaries

### Complete Project Directory Structure

```
denim-ai/                                # Monorepo root
├── README.md
├── docker-compose.yml                   # Full-stack dev environment
├── docker-compose.override.yml          # Local dev overrides
├── docker-compose.prod.yml              # Production deployment
├── .env.example                         # Environment variable template
├── .gitignore
├── .github/
│   └── workflows/
│       ├── ci.yml                       # Lint, test, build on PR
│       └── deploy.yml                   # Production deployment
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml                   # Python deps (uv/pip)
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/                    # Migration files
│   ├── models/                          # ML model files (gitignored, downloaded)
│   │   ├── .gitkeep
│   │   ├── yolov8_fabric.pt             # YOLOv8 defect detection weights
│   │   └── xgboost_delay.json           # XGBoost delay model
│   ├── storage/                         # Local file storage (Docker volume)
│   │   └── .gitkeep
│   └── app/
│       ├── main.py                      # FastAPI app, lifespan, router mounting
│       ├── core/
│       │   ├── config.py                # Settings (Pydantic BaseSettings)
│       │   ├── db.py                    # DB engine, session factory
│       │   ├── deps.py                  # get_current_user, get_tenant, require_permission
│       │   └── security.py              # JWT encode/decode, password hashing
│       ├── models/
│       │   └── base.py                  # TenantModel base, TimestampMixin, UUIDMixin
│       ├── services/
│       │   ├── storage.py               # StorageBackend, LocalStorageBackend
│       │   ├── ml_manager.py            # MLModelManager, model loading/config
│       │   ├── job_manager.py           # JobManager, background task dispatch
│       │   ├── ws_manager.py            # WebSocketManager, tenant-scoped pub/sub
│       │   └── audit.py                 # AuditService, dual logging
│       ├── modules/
│       │   ├── auth/
│       │   │   ├── routes.py            # POST /login, /register, /password-reset
│       │   │   ├── schemas.py           # LoginRequest, TokenResponse
│       │   │   └── service.py           # AuthService
│       │   ├── users/
│       │   │   ├── routes.py            # CRUD /users, role assignment
│       │   │   ├── models.py            # User, Role, Permission, UserFactory
│       │   │   ├── schemas.py           # UserCreate, UserUpdate, RoleConfig
│       │   │   └── service.py           # UserService, RBACService
│       │   ├── color_lab/
│       │   │   ├── routes.py            # /master_samples, /comparisons, /recipes
│       │   │   ├── models.py            # MasterSample, ColorComparison, Recipe
│       │   │   ├── schemas.py           # SampleUpload, ComparisonResult, RecipeOutput
│       │   │   └── service.py           # ColorAnalysisService, RecipeEngine
│       │   ├── quality_control/
│       │   │   ├── routes.py            # /inspections, /inspections/analyze
│       │   │   ├── models.py            # Inspection, Defect, InspectionImage
│       │   │   ├── schemas.py           # InspectionResult, DefectDetail
│       │   │   └── service.py           # DefectDetectionService (YOLOv8)
│       │   ├── delay_predictor/
│       │   │   ├── routes.py            # /predictions
│       │   │   ├── models.py            # DelayPrediction, PredictionInput
│       │   │   ├── schemas.py           # PredictionRequest, PredictionResult
│       │   │   └── service.py           # DelayPredictionService (XGBoost)
│       │   ├── dashboard/
│       │   │   ├── routes.py            # /dashboard/metrics, /dashboard/efficiency
│       │   │   ├── schemas.py           # DashboardMetrics, EfficiencyData
│       │   │   └── service.py           # DashboardAggregationService
│       │   ├── alerts/
│       │   │   ├── routes.py            # /alerts, /alerts/{id}/acknowledge
│       │   │   ├── models.py            # Alert (severity, source, status)
│       │   │   ├── schemas.py           # AlertCreate, AlertUpdate
│       │   │   └── service.py           # AlertService, AlertGenerator
│       │   ├── production_lines/
│       │   │   ├── routes.py            # /production_lines (Phase 2)
│       │   │   ├── models.py            # ProductionLine, LineStatus
│       │   │   ├── schemas.py           # LineCreate, LineUpdate
│       │   │   └── service.py           # ProductionLineService
│       │   └── jobs/
│       │       ├── routes.py            # GET /jobs/{id} (polling fallback)
│       │       ├── models.py            # Job (status, type, result)
│       │       └── schemas.py           # JobStatus, JobResult
│       └── ws/
│           └── routes.py               # WebSocket /ws endpoint
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── index.html
│   └── src/
│       ├── main.tsx                     # App entry point
│       ├── App.tsx                      # Root layout, providers
│       ├── index.css                    # Tailwind imports
│       ├── components/                  # Shared UI components
│       │   ├── ui/                      # shadcn/ui components
│       │   ├── Layout.tsx               # App shell (sidebar, header, main)
│       │   ├── Sidebar.tsx
│       │   ├── Header.tsx
│       │   ├── ErrorBoundary.tsx        # Reusable per-route error boundary
│       │   └── LoadingSkeleton.tsx
│       ├── features/
│       │   ├── auth/
│       │   │   ├── components/          # LoginForm, RegisterForm
│       │   │   ├── hooks/               # useAuth, useLogin
│       │   │   └── pages/               # LoginPage, RegisterPage
│       │   ├── color-lab/
│       │   │   ├── components/          # MasterSampleCard, ComparisonView, RecipePanel
│       │   │   ├── hooks/               # useMasterSamples, useColorComparison, useRecipes
│       │   │   └── pages/               # ColorLabPage, MasterSampleDetailPage
│       │   ├── quality-control/
│       │   │   ├── components/          # InspectionCard, DefectOverlay, QualityScore
│       │   │   ├── hooks/               # useInspections, useDefectAnalysis
│       │   │   └── pages/               # QualityControlPage, InspectionDetailPage
│       │   ├── delay-predictor/
│       │   │   ├── components/          # PredictionForm, RiskFactorChart, ResultCard
│       │   │   ├── hooks/               # usePredictions, useDelayHistory
│       │   │   └── pages/               # DelayPredictorPage
│       │   ├── dashboard/
│       │   │   ├── components/          # MetricsGrid, EfficiencyChart, QuickAccess
│       │   │   ├── hooks/               # useDashboardMetrics, useEfficiencyData
│       │   │   └── pages/               # DashboardPage
│       │   ├── alerts/
│       │   │   ├── components/          # AlertCard, AlertBadge, AlertTimeline
│       │   │   ├── hooks/               # useAlerts, useAlertActions
│       │   │   └── pages/               # AlertsPage
│       │   ├── production-lines/
│       │   │   ├── components/          # LineStatusCard, LineEfficiencyChart
│       │   │   ├── hooks/               # useProductionLines
│       │   │   └── pages/               # ProductionLinesPage (Phase 2)
│       │   └── admin/
│       │       ├── components/          # UserTable, RoleEditor, FactorySelector
│       │       ├── hooks/               # useUsers, useRoles
│       │       └── pages/               # UserManagementPage, RoleConfigPage
│       ├── hooks/
│       │   ├── useWebSocket.ts          # WebSocket connection, reconnection
│       │   └── useJobPolling.ts         # Fallback polling for job status
│       ├── stores/
│       │   ├── useLayoutStore.ts        # Sidebar, theme state
│       │   ├── useAuthStore.ts          # Auth token, current user
│       │   └── useWebSocketStore.ts     # Connection status, event queue
│       ├── lib/
│       │   ├── api.ts                   # API client config (auto-generated base)
│       │   ├── utils.ts                 # Shared utilities
│       │   └── constants.ts             # App-wide constants
│       └── routes/
│           └── __root.tsx               # TanStack Router route tree
│
├── tests/                               # Backend tests
│   ├── conftest.py                      # Test DB, tenant fixtures, auth helpers
│   ├── factories.py                     # Test data factories
│   ├── modules/
│   │   ├── auth/
│   │   │   └── test_routes.py
│   │   ├── color_lab/
│   │   │   ├── test_routes.py
│   │   │   └── test_service.py
│   │   ├── quality_control/
│   │   │   ├── test_routes.py
│   │   │   └── test_service.py
│   │   ├── delay_predictor/
│   │   │   ├── test_routes.py
│   │   │   └── test_service.py
│   │   ├── dashboard/
│   │   │   └── test_routes.py
│   │   └── alerts/
│   │       ├── test_routes.py
│   │       └── test_service.py
│   └── services/
│       ├── test_storage.py
│       ├── test_ml_manager.py
│       ├── test_job_manager.py
│       └── test_ws_manager.py
│
└── frontend/tests/                      # Frontend tests
    ├── setup.ts
    ├── features/
    │   ├── color-lab/
    │   ├── quality-control/
    │   ├── delay-predictor/
    │   └── dashboard/
    └── e2e/                             # Playwright E2E tests
        ├── auth.spec.ts
        ├── color-lab.spec.ts
        ├── quality-control.spec.ts
        └── dashboard.spec.ts
```

### Architectural Boundaries

**API Boundaries:**

| Boundary | Endpoints | Auth Required | Tenant Scoped |
|---|---|---|---|
| Auth | `/api/v1/login`, `/register`, `/password-reset` | No (public) | N/A |
| Users | `/api/v1/users` | Yes (Admin/Supervisor) | Yes |
| Color Lab | `/api/v1/master_samples`, `/comparisons`, `/recipes` | Yes (Color Lab Tech) | Yes |
| Quality Control | `/api/v1/inspections` | Yes (QC Inspector) | Yes |
| Delay Predictor | `/api/v1/predictions` | Yes (Production Planner) | Yes |
| Dashboard | `/api/v1/dashboard/*` | Yes (All roles) | Yes |
| Alerts | `/api/v1/alerts` | Yes (All roles) | Yes |
| Jobs | `/api/v1/jobs/{id}` | Yes (Job owner) | Yes |
| WebSocket | `/ws` | Yes (JWT on connect) | Yes |
| Health | `/api/v1/health` | No | No |

**Service Boundaries:**

```
┌─────────────────────────────────────────────────────┐
│ FastAPI Application                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Routes   │→ │ Services │→ │ Models (SQLModel) │  │
│  │ (API)    │  │ (Logic)  │  │ (DB Access)       │  │
│  └──────────┘  └────┬─────┘  └──────────────────┘  │
│                     │                                │
│         ┌───────────┼───────────┐                   │
│         ▼           ▼           ▼                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │ Storage  │ │ ML Mgr   │ │ Job Mgr  │           │
│  │ Backend  │ │ (Models) │ │ (Tasks)  │           │
│  └──────────┘ └──────────┘ └────┬─────┘           │
│                                  │                  │
│                           ┌──────▼─────┐           │
│                           │ WS Manager │           │
│                           │ (Push)     │           │
│                           └────────────┘           │
└─────────────────────────────────────────────────────┘
```

- **Routes → Services:** Routes handle HTTP/validation only. All business logic in services.
- **Services → Models:** Services call models for DB operations. No direct DB access from routes.
- **Services → Shared Services:** Domain services use StorageBackend, MLModelManager, JobManager as needed via dependency injection.
- **JobManager → WebSocketManager:** Completed jobs push notifications through WS.

**Data Boundaries:**

- Every DB query must include `tenant_id` filter (enforced via `TenantModel` base class and `get_tenant` dependency)
- Image files stored in tenant-scoped paths: `storage/{tenant_id}/{module}/{filename}`
- ML models are global (not tenant-scoped) — shared inference for all tenants
- Audit logs are tenant-scoped for in-app queries, global in stdout logs

### Requirements to Structure Mapping

| FR Category | Backend Module | Frontend Feature | Shared Services Used |
|---|---|---|---|
| Auth & Access (FR1-FR6) | `modules/auth/`, `modules/users/`, `core/security.py` | `features/auth/`, `features/admin/` | Audit |
| Color Lab (FR7-FR16) | `modules/color_lab/` | `features/color-lab/` | Storage, MLManager, JobManager, WS |
| Quality Control (FR17-FR24) | `modules/quality_control/` | `features/quality-control/` | Storage, MLManager, JobManager, WS, Alerts |
| Delay Predictor (FR25-FR30) | `modules/delay_predictor/` | `features/delay-predictor/` | MLManager, JobManager, WS |
| Dashboard (FR31-FR37) | `modules/dashboard/` | `features/dashboard/` | WS |
| Alerts (FR38-FR42) | `modules/alerts/` | `features/alerts/` | WS |
| User Management (FR43-FR48) | `modules/users/` | `features/admin/` | Audit |

### Data Flow

```
User Action → Frontend Feature
  → API Client (auto-generated, typed)
    → FastAPI Route (auth + tenant check)
      → Service (business logic)
        → [If ML needed] JobManager.dispatch()
          → Background Task → ML Service → Job.complete()
            → WebSocketManager.push(tenant, event)
              → Frontend WebSocket → TanStack Query invalidation → UI update
        → [If CRUD] SQLModel → PostgreSQL
      → Response (camelCase JSON)
    → TanStack Query cache update
  → Component re-render
```

## Architecture Validation Results

### Coherence Validation

**Decision Compatibility:** All technology choices are fully compatible. Python backend stack (FastAPI + SQLModel + PostgreSQL + Alembic) and TypeScript frontend stack (React + Vite + TanStack + Zustand + Tailwind/shadcn) are well-integrated through auto-generated API client and Docker Compose. No version conflicts or contradictory decisions.

**Pattern Consistency:** Naming conventions cleanly separate at the language boundary with Pydantic alias_generator handling the snake_case → camelCase transformation. By-feature organization is consistent across both backend (`modules/`) and frontend (`features/`). All communication patterns (REST, WebSocket, error responses) follow unified structures.

**Structure Alignment:** Project structure directly supports all architectural decisions. Each FR category maps to a specific module/feature pair. Shared services are centralized and injected where needed. Boundaries between routes, services, and models are clear and enforced.

### Requirements Coverage Validation

**Functional Requirements:** All 48 FRs across 7 categories are architecturally supported. Each FR category maps to a dedicated backend module and frontend feature with clear service boundaries.

| FR Range | Coverage | Architectural Home |
|---|---|---|
| FR1-FR6 (Auth & Access) | Full | `auth/`, `users/`, `core/security.py` |
| FR7-FR16 (Color Lab) | Full | `color_lab/` + Storage, MLManager, JobManager |
| FR17-FR24 (Quality Control) | Full | `quality_control/` + Storage, MLManager, JobManager, Alerts |
| FR25-FR30 (Delay Predictor) | Full | `delay_predictor/` + MLManager, JobManager |
| FR31-FR37 (Dashboard) | Full | `dashboard/` + WebSocket |
| FR38-FR42 (Alerts) | Full | `alerts/` + WebSocket |
| FR43-FR48 (User Management) | Full | `users/` + Audit |

**Non-Functional Requirements:**

| NFR Area | Architectural Support | Status |
|---|---|---|
| Performance | Background task pattern decouples ML inference from API response | Covered |
| Security | JWT + RBAC + tenant isolation + bcrypt + rate limiting + audit logging | Covered |
| Scalability | Storage abstraction, configurable ML loading, Docker, independent scaling paths | Covered |
| Reliability | Health checks, graceful ML degradation, structured logging, zero data loss | Covered |

### Implementation Readiness Validation

**Decision Completeness:** All critical and important decisions documented with specific technology choices. Deferred decisions explicitly called out with migration pathways.

**Structure Completeness:** Project tree specified to file level for all modules. Every backend module has routes, models, schemas, and service files. Every frontend feature has components, hooks, and pages directories.

**Pattern Completeness:** All 17 conflict areas resolved with conventions, examples, and enforcement mechanisms.

### Gap Analysis Results

**Gaps Identified and Resolved:**

1. **(Important — Resolved)** Factory-level data scoping: `core/deps.py` dependency chain extended to resolve `factory_ids` alongside `tenant_id` and role. Factory-scoped users get both `tenant_id` AND `factory_id` query filters. Company-level users skip factory filter.

**No Critical Gaps Found.**

### Architecture Completeness Checklist

**Requirements Analysis**
- [x] Project context thoroughly analyzed (48 FRs, 7 categories)
- [x] Scale and complexity assessed (Medium-High, 20 tenants × 5 factories)
- [x] Technical constraints identified (no training data, factory floor conditions)
- [x] Cross-cutting concerns mapped (7 concerns)

**Architectural Decisions**
- [x] Critical decisions documented (multi-tenancy, auth, ML pattern, API versioning)
- [x] Technology stack fully specified (FastAPI + React + PostgreSQL + Docker)
- [x] Integration patterns defined (REST, WebSocket, background tasks)
- [x] Performance considerations addressed (background tasks, configurable ML loading)

**Implementation Patterns**
- [x] Naming conventions established (DB, API, Python, TypeScript, WebSocket)
- [x] Structure patterns defined (by-feature backend/frontend, separate tests)
- [x] Communication patterns specified (WebSocket events, error responses, API format)
- [x] Process patterns documented (error handling, loading states)

**Project Structure**
- [x] Complete directory structure defined (file-level detail)
- [x] Component boundaries established (routes → services → models)
- [x] Integration points mapped (shared services, WebSocket, job tracking)
- [x] Requirements to structure mapping complete (7 FR categories → modules)

## UX Architecture Decisions

### Design Direction

**Selected: Direction 1 — Clean Professional** (scored 23/25 across readability, data density, mobile suitability, performance, and color accuracy).

Six directions were evaluated as interactive HTML mockups (see `ux-design-directions.html`):

| # | Direction | Score | Summary |
|---|---|---|---|
| 1 | **Clean Professional (Selected)** | 23/25 | Dark navy sidebar, white content area, blue primary accent, orange data values. Standard SaaS work-application aesthetic. |
| 2 | Soft Neutral | 22/25 | Warmer stone/gray tones. More textile/craft-industry feel. |
| 3 | Dark Professional | 19/25 | Professional dark mode. Good for low-light; poor in bright factory environments. |
| 4 | Compact Data-Dense | 21/25 | Tighter spacing for power users. Not factory-floor friendly. |
| 5 | Factory-Friendly | 22/25 | Larger touch targets (48px+), bolder status colors. Less data per screen. |
| 6 | Blue Tint | 21/25 | Blue-tinted backgrounds for brand identity. May affect color accuracy perception. |

**Why Clean Professional wins:**
- White backgrounds provide maximum contrast under factory lighting with glare
- Zero GPU-heavy effects — no blur, glow, or transparency compositing
- Neutral white/gray backgrounds don't tint color swatch perception (critical for Color Lab)
- Standard responsive patterns work reliably across all devices
- Factory workers recognize this as "work software" not "entertainment software"

### Design System & Tokens

**Framework:** Tailwind CSS 4.x + shadcn/ui (aligned with starter template).

**Implementation approach:** Extend shadcn/ui components with custom variant props rather than creating wrapper components. Variants compose with existing shadcn/ui props (size, disabled, etc.).

**Design Tokens (Clean Professional palette):**

| Token | Value | Purpose |
|---|---|---|
| `--background` | #f5f6f8 | App background |
| `--surface` | #ffffff | Card/panel backgrounds |
| `--foreground` | #111827 | Primary text |
| `--muted` | #6b7280 | Secondary text |
| `--border` | #e5e7eb | Default borders |
| `--sidebar-bg` | #0f172a | Dark navy sidebar |
| `--sidebar-text` | #94a3b8 | Sidebar label text |
| `--sidebar-active` | #2563eb | Sidebar active highlight |
| `--primary` | #2563eb | Primary actions, buttons, navigation |
| `--data-accent` | #ea580c | Process parameters, data values in JetBrains Mono |
| `--status-pass` | #059669 | PASS / success / validated |
| `--status-fail` | #dc2626 | FAIL / error / critical |
| `--status-warning` | #d97706 | WARNING / medium severity |

**Typography:**
- **UI typeface:** Inter — clean sans-serif, excellent at small sizes for dense data tables
- **Data typeface:** JetBrains Mono — used exclusively for measured/calculated values (Delta E, confidence %, batch IDs, recipe parameters)
- **Body minimum:** 14px — ensures readability on factory floor monitors and mobile
- **Type scale:** 8px base unit, 1.25 ratio (11px–24px range)

**Spacing:** 8px base unit. All spacing values are multiples of 8px (4px tight → 48px page-level).

### Layout Architecture

**App Shell Structure:**

| Element | Dimension | Notes |
|---|---|---|
| Sidebar | 200px (desktop), 64px collapsed (tablet), bottom nav (mobile) | Icon + text labels; blue active highlight |
| Top bar | 48px height | Breadcrumb navigation + notification bell + user avatar |
| Toolbar tabs | 48px height | Module sub-navigation (e.g., Analyze / Compare / Formula / Simulate) |
| Left panel | 50% width (desktop) | Upload zone and input controls. Persists across tab switches. |
| Right panel | 50% width (desktop) | Results, analysis, comparisons. Scrolls independently. |
| Touch targets | 44px minimum, 48px primary actions | All interactive elements |

**Consistent Module Grammar:** Every module follows the same structural pattern: sidebar navigation → toolbar tabs → two-panel layout (input left, results right). A user who learns one module can navigate any module.

### Responsive Strategy

**Desktop-First, Factory-Aware.**

| Breakpoint | Density | Layout | Target Users |
|---|---|---|---|
| Desktop (1280px+) | Full | Sidebar (200px) + toolbar + two-panel side-by-side | Carlos, Amara, Nadia |
| Tablet (768–1279px) | Medium | Sidebar collapsed (64px icons) + single panel with tab switching | Fatima, David |
| Mobile (<768px) | Minimal | Bottom navigation bar (5 icons) + single panel + swipe | On-the-go supervisors, quick inspections |

**Mobile MVP Scope:** All modules accessible. Upload and view results for Color Lab and QC. Dashboard and alerts fully functional. Parametric tuning adapted for touch with larger controls. Complex multi-panel views collapse to single-column with tab switching.

### UX Status & Feedback Patterns

**Triple Reinforcement Rule:** Every status indicator uses color + icon + text. Never rely on color alone.

| Status | Color | Icon | Text | Border |
|---|---|---|---|---|
| PASS / Success | Green (#059669) | Checkmark circle | "PASS" / "Validated" | Green left border |
| WARNING / Medium | Amber (#d97706) | Alert triangle | "WARNING" / "Medium Risk" | Amber left border |
| FAIL / Critical | Red (#dc2626) | X circle | "FAIL" / "High Risk" | Red left border |
| Processing | Blue (#2563eb) | Info circle | "Processing" / "Analyzing" | Blue left border |
| Predicted / Simulated | Blue at 60% opacity | Dashed border + "SIM" badge | "Predicted" / "Simulated" | Dashed border |

**Predicted vs Actual Data Distinction (Critical for Color Lab):**

| Data Type | Border | Opacity | Badge | Font |
|---|---|---|---|---|
| Measured / Actual | Solid | 100% | None | JetBrains Mono, full weight |
| Predicted / Simulated | Dashed (2px) | 60% accent colors | "SIM" badge (blue) | JetBrains Mono, normal weight |
| Validated | Solid + green | 100% | Checkmark icon | JetBrains Mono, full weight |

### Custom UI Components

14 custom components required beyond shadcn/ui base. Implementation prioritized by sprint:

**Phase 1 — Core Flow (Sprint 1–2):**

| Component | Purpose | Used In |
|---|---|---|
| `ImageUploadZone` | Drag-drop + camera capture entry point for all image-based AI analysis | QC, Color Lab |
| `ScanningOverlay` | Blue sweep animation on uploaded image during AI processing | QC, Color Lab |
| `StatusCard` | Summary result card (PASS/FAIL/WARNING) at top of result panels | All modules |
| `DefectBoundingBox` | Overlay on images showing AI-detected defects with type + confidence | QC |
| `ColorSwatchPanel` | Color swatch display with LAB values and per-zone breakdown | Color Lab |

**Phase 2 — Simulation & Prediction (Sprint 2–3):**

| Component | Purpose | Used In |
|---|---|---|
| `ParametricSliderGroup` | Grouped parameter tuning controls with live preview (debounced 300ms) | Color Lab Simulate |
| `ConfidenceGauge` | Arc gauge (0-100%) for AI prediction confidence | Color Lab, Delay Predictor |
| `DeltaEAnnotation` | Per-zone Delta E comparison values with PASS/FAIL status | Color Lab |
| `ComparisonLayout` | Side-by-side panels for predicted vs actual, or scenario A vs B | Color Lab Validate, Delay Predictor |
| `RiskFactorCard` | Individual risk factor with weighted impact + actionable suggestion | Delay Predictor |

**Phase 3 — Dashboard & Management (Sprint 3–4):**

| Component | Purpose | Used In |
|---|---|---|
| `MetricCard` | Dashboard KPI cards with value, trend indicator, sparkline | Dashboard |
| `LineStatusRow` | Production line summary row with status, efficiency, output | Dashboard |
| `AlertFeed` | Severity-sorted notification list with acknowledge actions | Dashboard, Sidebar |
| `PendingValidationQueue` | Simulations awaiting production validation with reminder status | Color Lab |

### UX Interaction Mechanics

**Mechanic 1 — Image Upload → AI Analysis:**
- Upload accepted → image displays instantly (optimistic)
- Scanning overlay sweeps across image (1–3 seconds)
- Results appear progressively (bounding boxes, zone annotations)
- StatusCard summarizes at top of right panel

**Mechanic 2 — Formula Simulation (Parametric Tuning):**
- Sliders adjust recipe variables (indigo concentration, wash duration, enzyme level, temperature)
- Client-side color approximation updates instantly as sliders move
- Full backend ML simulation fires after 300ms of slider inactivity (debounced)
- Confidence gauge visible alongside predicted output
- "Commit to Batch" creates pending validation record

**Mechanic 3 — Expected vs Actual Validation (Closed Loop):**
- Entry via pending queue badge on Color Lab sidebar OR reminder notification
- Side-by-side: LEFT = predicted (dashed border, "SIM" badge), RIGHT = actual upload zone
- Delta E (CIEDE2000) calculated per zone between predicted and actual
- Result: VALIDATED (green border + checkmark) or DEVIATION DETECTED (annotations + suggested cause)
- Validation feeds ML model for continuous improvement

**Mechanic 4 — Delay Prediction What-If:**
- Parameter form pre-populated with current order details
- "Predict" triggers XGBoost model → risk level + contributing factors
- Each risk factor is actionable with suggested adjustment
- Side-by-side scenario comparison for what-if iterations

### UX Enforcement Guidelines

**All AI Agents MUST:**
- Use design tokens from the Clean Professional palette — no hardcoded colors
- Implement triple reinforcement (color + icon + text) on all status indicators
- Distinguish predicted/simulated data with dashed borders, 60% opacity, and "SIM" badge
- Use JetBrains Mono for all measured/calculated values
- Meet 44px minimum touch targets (48px for primary actions)
- Place custom components in `frontend/src/components/` (shared) or `frontend/src/features/{module}/components/` (module-specific)
- Follow shadcn/ui variant pattern (cva) for all custom component variants
- Use verb-first button language ("Generate Formula", not "Formula Generation")
- Reserve modals for destructive actions only — use optimistic UI + toast + undo for routine actions
- Use skeleton screens (not spinners) for loading states
- Implement the consistent module grammar: sidebar → toolbar tabs → two-panel layout

### Architecture Readiness Assessment

**Overall Status:** READY FOR IMPLEMENTATION

**Confidence Level:** High

**Key Strengths:**
- Clean separation between starter template foundations and custom domain logic
- Multi-tenancy and RBAC are architecturally pervasive — not bolted on
- ML inference decoupled from API response via background tasks + WebSocket
- Storage and caching abstractions enable infrastructure evolution without code changes
- Auto-generated API client ensures frontend/backend type safety
- Every FR category has a clear architectural home

**Areas for Future Enhancement:**
- Redis caching layer when performance optimization is needed
- S3 migration for image storage at scale
- Celery/ARQ for distributed task processing across multiple workers
- Cloud provider selection and managed service integration
- Mobile app architecture (React Native, Phase 3)

### Implementation Handoff

**AI Agent Guidelines:**
- Follow all architectural decisions exactly as documented
- Use implementation patterns consistently across all components
- Respect project structure and boundaries
- Include `tenant_id` AND `factory_id` scoping on all new data models and queries
- Refer to this document for all architectural questions

**First Implementation Priority:**
1. Initialize project from Official Full-Stack FastAPI Template
2. Extend with multi-tenant data model (`TenantModel` base class)
3. Build RBAC extension (`core/deps.py` with tenant + factory + role resolution)
4. Implement shared services (storage, job manager, WebSocket manager)
5. Build domain modules in order: Auth → Color Lab → QC → Delay Predictor → Dashboard → Alerts
