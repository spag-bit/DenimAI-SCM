# Story 1.8: Platform Services Infrastructure

Status: ready-for-dev

## Story

As a **platform user**,
I want **the platform to support real-time notifications, file storage, and background processing**,
so that **ML-powered features in later modules can deliver results asynchronously and files are managed securely**.

## Acceptance Criteria

### AC 1: Storage Abstraction Layer with Tenant-Scoped Paths
**Given** the storage abstraction layer is implemented
**When** a file is saved via `StorageBackend.save()`
**Then** it is stored at the tenant-scoped path `/{tenant_id}/{module}/{filename}`
**And** it can be retrieved via `StorageBackend.get()` and `get_url()`

### AC 2: Job Tracking System with Lifecycle Management
**Given** a background job is dispatched via `JobManager`
**When** the job is created
**Then** a job record is persisted with status `pending` and a `job_id` is returned
**And** the job progresses through `processing` → `completed` or `failed`

### AC 3: WebSocket Notification on Job Completion
**Given** a job completes
**When** the result is ready
**Then** a WebSocket event (`job.completed` or `job.failed`) is pushed to the user's tenant channel

### AC 4: Tenant-Scoped WebSocket Authentication
**Given** an authenticated user
**When** they connect to the WebSocket endpoint (`/ws`)
**Then** they receive only events scoped to their tenant
**And** the connection authenticates via JWT

### AC 5: WebSocket Reconnection with Exponential Backoff
**Given** a WebSocket connection drops
**When** the frontend detects disconnection
**Then** it reconnects with exponential backoff

### AC 6: Dual Audit Logging (DB + JSON Stdout)
**Given** an administrative or security-relevant action occurs
**When** the audit service records it
**Then** the event is written to both the `audit_log` DB table and structured JSON stdout

### AC 7: Job Status Polling Fallback
**Given** the WebSocket is unavailable or disconnected
**When** a user needs job status
**Then** they can poll `GET /api/v1/jobs/{id}` for current status and results

## Tasks / Subtasks

- [ ] Task 1: Create Storage Abstraction Layer (AC: 1)
  - [ ] 1.1 Create `backend/app/services/__init__.py` — services package init
  - [ ] 1.2 Create `backend/app/services/storage.py` — `StorageBackend` abstract base class with methods: `save(tenant_id, module, filename, file_data) -> str`, `get(file_path) -> bytes`, `delete(file_path) -> bool`, `get_url(file_path) -> str`
  - [ ] 1.3 Implement `LocalStorageBackend(StorageBackend)` using `settings.STORAGE_ROOT` (default: `./storage/`) with tenant-scoped directory structure `{STORAGE_ROOT}/{tenant_id}/{module}/`
  - [ ] 1.4 Add `STORAGE_ROOT` and `STORAGE_BACKEND` config to `backend/app/core/config.py` Settings class
  - [ ] 1.5 Create `get_storage()` dependency in `backend/app/api/deps.py` that returns the configured storage backend instance
  - [ ] 1.6 Create `.gitkeep` in `backend/storage/` directory (for local filesystem storage in development)
  - [ ] 1.7 Add `storage/` volume mount to `docker-compose.yml` and `docker-compose.override.yml`

- [ ] Task 2: Create Job Tracking Models and Database (AC: 2, 7)
  - [ ] 2.1 Create `backend/app/modules/jobs/__init__.py` — jobs module init
  - [ ] 2.2 Create `backend/app/modules/jobs/models.py` — `Job(TenantModel, table=True)` with fields: `id`, `tenant_id`, `user_id` (FK to User), `type` (Enum: defect_detection, color_analysis, delay_prediction, recipe_generation), `status` (Enum: pending, processing, completed, failed), `input_params` (JSON), `result` (JSON), `error` (TEXT), `created_at`, `completed_at`
  - [ ] 2.3 Create `backend/app/modules/jobs/schemas.py` — `JobPublic`, `JobStatus` (enum schema), `JobType` (enum schema), `JobResult` using `CamelModel`
  - [ ] 2.4 Update `backend/app/models/__init__.py` — re-export Job model
  - [ ] 2.5 Create Alembic migration for `job` table with indexes on `(tenant_id, status)`, `(tenant_id, user_id)`, `(tenant_id, created_at)`

- [ ] Task 3: Create Job Manager Service (AC: 2, 3)
  - [ ] 3.1 Create `backend/app/services/job_manager.py` — `JobManager` class
  - [ ] 3.2 Implement `create_job(tenant_id, user_id, job_type, input_params) -> Job` — creates job with `pending` status
  - [ ] 3.3 Implement `update_job_status(job_id, status, result=None, error=None)` — updates job status and completed_at timestamp
  - [ ] 3.4 Implement `get_job(job_id, tenant_id) -> Job | None` — retrieves job with tenant scoping
  - [ ] 3.5 Implement `dispatch_job(job: Job, handler: Callable)` — executes handler in background using FastAPI `BackgroundTasks`, updates status to `processing`, then calls handler with job
  - [ ] 3.6 Add WebSocket notification on job completion/failure (calls `WebSocketManager.broadcast()` with `job.completed` or `job.failed` event)

- [ ] Task 4: Create WebSocket Manager Service (AC: 3, 4)
  - [ ] 4.1 Create `backend/app/services/ws_manager.py` — `WebSocketManager` singleton class
  - [ ] 4.2 Implement connection registry: `Dict[str, Dict[str, WebSocket]]` mapping tenant_id → {connection_id: websocket}
  - [ ] 4.3 Implement `connect(tenant_id, connection_id, websocket)` — registers WebSocket connection for tenant channel
  - [ ] 4.4 Implement `disconnect(tenant_id, connection_id)` — removes WebSocket from registry
  - [ ] 4.5 Implement `broadcast(tenant_id, event_type, payload)` — sends JSON message to all connections in tenant channel: `{"type": event_type, "payload": payload, "timestamp": ISO8601}`
  - [ ] 4.6 Implement `send_to_user(tenant_id, user_id, event_type, payload)` — sends to specific user's connections (extend registry to track user_id per connection)
  - [ ] 4.7 Handle connection errors gracefully (auto-cleanup on send failure)

- [ ] Task 5: Create WebSocket Routes (AC: 4)
  - [ ] 5.1 Create `backend/app/ws/__init__.py` — WebSocket package init
  - [ ] 5.2 Create `backend/app/ws/routes.py` — WebSocket endpoint
  - [ ] 5.3 Implement `@router.websocket("/ws")` endpoint with JWT authentication via query param `?token={jwt}`
  - [ ] 5.4 Extract `tenant_id` and `user_id` from JWT, register connection with `WebSocketManager`
  - [ ] 5.5 Keep connection alive with ping/pong every 30 seconds
  - [ ] 5.6 On disconnect, unregister from WebSocketManager
  - [ ] 5.7 Register WebSocket router in `backend/app/api/main.py`

- [ ] Task 6: Create Job Status API Routes (AC: 7)
  - [ ] 6.1 Create `backend/app/modules/jobs/routes.py` — Job status endpoints
  - [ ] 6.2 Implement `GET /api/v1/jobs/{id}` — retrieve job status and result (tenant-scoped, user can only access their own jobs or superuser can access all)
  - [ ] 6.3 Implement `GET /api/v1/jobs` — list user's jobs with pagination and status filtering (query params: `status`, `type`, `page`, `limit`)
  - [ ] 6.4 Register job routes in `backend/app/api/main.py`

- [ ] Task 7: Create Audit Service (AC: 6)
  - [ ] 7.1 Create `backend/app/services/audit.py` — `AuditService` class
  - [ ] 7.2 Create `backend/app/modules/audit/__init__.py` — audit module init
  - [ ] 7.3 Create `backend/app/modules/audit/models.py` — `AuditLog(TenantModel, table=True)` with fields: `id`, `tenant_id`, `user_id` (FK to User, nullable), `action` (VARCHAR), `resource_type` (VARCHAR), `resource_id` (UUID, nullable), `details` (JSON), `timestamp` (auto-set)
  - [ ] 7.4 Update `backend/app/models/__init__.py` — re-export AuditLog model
  - [ ] 7.5 Create Alembic migration for `audit_log` table with indexes on `(tenant_id, timestamp)`, `(tenant_id, user_id)`, `(tenant_id, action)`
  - [ ] 7.6 Implement `AuditService.log(tenant_id, user_id, action, resource_type, resource_id, details)` — writes to both DB (AuditLog table) and structured JSON stdout via Python logging
  - [ ] 7.7 Configure structured JSON logging in `backend/app/core/config.py` — add audit logger with JSON formatter
  - [ ] 7.8 Add `get_audit_service()` dependency to `backend/app/api/deps.py`

- [ ] Task 8: Create Frontend WebSocket Hook (AC: 5)
  - [ ] 8.1 Create `frontend/src/hooks/useWebSocket.ts` — React hook for WebSocket connection
  - [ ] 8.2 Implement connection with JWT from auth store: `ws://localhost/ws?token={jwt}` (wss:// in production)
  - [ ] 8.3 Implement reconnection logic with exponential backoff (initial: 1s, max: 30s, multiplier: 2x)
  - [ ] 8.4 Parse incoming messages as `{type, payload, timestamp}` and dispatch to registered event handlers
  - [ ] 8.5 Provide `subscribe(eventType, handler)` and `unsubscribe(eventType, handler)` interface
  - [ ] 8.6 Auto-connect on mount, disconnect on unmount, reconnect on connection drop
  - [ ] 8.7 Store connection state in Zustand store (`useWebSocketStore.ts`) with states: `disconnected`, `connecting`, `connected`, `reconnecting`

- [ ] Task 9: Create Frontend WebSocket Store (AC: 5)
  - [ ] 9.1 Create `frontend/src/stores/useWebSocketStore.ts` — Zustand store for WebSocket state
  - [ ] 9.2 State: `connectionStatus` (enum), `reconnectAttempts` (number), `lastError` (string | null)
  - [ ] 9.3 Actions: `setStatus(status)`, `incrementReconnectAttempts()`, `resetReconnectAttempts()`, `setError(error)`

- [ ] Task 10: Create Frontend Job Polling Hook (AC: 7)
  - [ ] 10.1 Create `frontend/src/hooks/useJobPolling.ts` — TanStack Query hook for job status polling
  - [ ] 10.2 Implement `useJobPolling(jobId, options)` — polls `GET /api/v1/jobs/{id}` every 2 seconds until status is `completed` or `failed`
  - [ ] 10.3 Stop polling when job is complete or WebSocket delivers result
  - [ ] 10.4 Use `refetchInterval` with conditional logic based on job status

- [ ] Task 11: Integrate WebSocket with TanStack Query (AC: 3)
  - [ ] 11.1 Update `frontend/src/App.tsx` — initialize `useWebSocket()` at app root level
  - [ ] 11.2 Subscribe to `job.completed` and `job.failed` events
  - [ ] 11.3 On job event, invalidate relevant TanStack Query keys based on job type (e.g., `job.completed` with `type=defect_detection` invalidates `["inspections"]` query)
  - [ ] 11.4 Trigger UI toast notification on job completion/failure

- [ ] Task 12: Write Tests (AC: 1-7)
  - [ ] 12.1 Create `backend/tests/services/__init__.py` — services tests init
  - [ ] 12.2 Create `backend/tests/services/test_storage.py` — LocalStorageBackend tests:
    - `test_save_creates_tenant_scoped_path`
    - `test_get_retrieves_saved_file`
    - `test_delete_removes_file`
    - `test_get_url_returns_correct_path`
    - `test_save_creates_directories_if_not_exist`
  - [ ] 12.3 Create `backend/tests/services/test_job_manager.py` — JobManager tests:
    - `test_create_job_returns_pending_status`
    - `test_update_job_status_to_completed`
    - `test_dispatch_job_executes_handler`
    - `test_job_completion_triggers_websocket_event`
  - [ ] 12.4 Create `backend/tests/services/test_ws_manager.py` — WebSocketManager tests:
    - `test_connect_registers_websocket`
    - `test_disconnect_removes_websocket`
    - `test_broadcast_sends_to_all_tenant_connections`
    - `test_broadcast_does_not_send_to_other_tenants`
  - [ ] 12.5 Create `backend/tests/ws/test_routes.py` — WebSocket endpoint tests:
    - `test_websocket_connect_with_valid_jwt`
    - `test_websocket_rejects_invalid_jwt`
    - `test_websocket_receives_tenant_scoped_events`
  - [ ] 12.6 Create `backend/tests/modules/jobs/test_routes.py` — Job API tests:
    - `test_get_job_returns_job_status`
    - `test_get_job_rejects_cross_tenant_access`
    - `test_list_jobs_returns_user_jobs`
  - [ ] 12.7 Create `backend/tests/services/test_audit.py` — AuditService tests:
    - `test_audit_log_writes_to_db`
    - `test_audit_log_writes_to_stdout_json`
    - `test_audit_log_includes_tenant_user_action`
  - [ ] 12.8 Update `backend/tests/conftest.py` — add fixtures: `test_job`, `test_storage_backend`, `mock_websocket_manager`
  - [ ] 12.9 Verify all existing tests still pass after infrastructure additions
  - [ ] 12.10 Create frontend test for WebSocket reconnection logic (mock WebSocket connection drop)

## Dev Notes

### Technical Requirements & Constraints

**CRITICAL: This story establishes the SHARED INFRASTRUCTURE used by ALL domain modules (Stories 2.1-6.3). Every ML-powered feature depends on Job tracking + WebSocket notifications. Every file upload depends on Storage abstraction. Get the interfaces right.**

**Storage Abstraction Strategy (Architecture Mandate):**
- MVP uses `LocalStorageBackend` storing files in `./storage/` directory
- Interface designed for future S3/MinIO swap via config change (zero code changes in domain modules)
- Tenant-scoped paths prevent cross-tenant file access: `{STORAGE_ROOT}/{tenant_id}/{module}/{filename}`
- Module names: `color_lab`, `quality_control`, `delay_predictor` (matches RBAC module names)
- File URLs are local filesystem paths for MVP (e.g., `/storage/tenant-123/color_lab/sample-001.jpg`)
- S3 implementation will return pre-signed URLs with expiration

**Job Tracking System Pattern (Architecture Mandate):**
- Background task pattern decouples ML inference from API response time (NFR1: defect detection <800ms would fail if synchronous)
- Upload endpoint creates job with `pending` status, returns `job_id` immediately (< 100ms response)
- Background task updates status to `processing`, executes ML model, updates to `completed` or `failed`
- Job completion triggers WebSocket push AND invalidates TanStack Query cache
- Polling fallback for when WebSocket is disconnected (mobile networks, reconnection gaps)

**WebSocket Architecture (Architecture Mandate):**
- Single endpoint `/ws` serves ALL real-time events (job completion, alerts, dashboard updates)
- Tenant-scoped channels ensure user only receives events for their tenant (critical security boundary)
- Event types: `job.completed`, `job.failed`, `alert.new`, `alert.updated`, `dashboard.refresh`
- In-memory pub/sub for MVP (single-instance deployment) — Redis Pub/Sub adapter for future multi-instance scaling
- JWT authentication via query param `?token={jwt}` (WebSocket doesn't support headers)
- Frontend reconnection with exponential backoff (1s → 2s → 4s → 8s → 16s → 30s max)

**Audit Logging Strategy (Architecture Mandate):**
- Dual logging: DB table (queryable in-app) + JSON stdout (operational aggregation)
- DB: `audit_log` table with tenant scoping for compliance queries (who deleted what, when)
- Stdout: structured JSON for future log aggregation (CloudWatch, Datadog, etc.)
- Log critical events: user creation, role changes, user deactivation, job failures, config changes
- NOT for all API requests (too verbose) — only security-relevant and administrative actions

**API Conventions (established in Stories 1.1-1.3 — DO NOT deviate):**
- All endpoints under `/api/v1/` prefix
- JSON response fields: **camelCase** (via Pydantic `alias_generator = to_camel` on `CamelModel`)
- Error responses: `{ "detail": "...", "code": "ERROR_CODE" }` via `AppHTTPException`
- WebSocket messages also use camelCase for payload fields

### Architecture Compliance

**Backend Organization — MUST follow this structure:**
```
backend/app/
├── api/
│   ├── deps.py             # UPDATE: add get_storage(), get_audit_service()
│   └── main.py             # UPDATE: register job routes, WebSocket routes
├── core/
│   └── config.py           # UPDATE: add STORAGE_ROOT, STORAGE_BACKEND, audit logging config
├── models/
│   └── __init__.py         # UPDATE: re-export Job, AuditLog
├── modules/
│   ├── audit/              # NEW module
│   │   ├── __init__.py
│   │   └── models.py       # AuditLog table
│   └── jobs/               # NEW module
│       ├── __init__.py
│       ├── models.py       # Job table, JobType enum, JobStatus enum
│       ├── schemas.py      # JobPublic, JobStatus, JobType
│       └── routes.py       # GET /jobs/{id}, GET /jobs
├── services/               # NEW package
│   ├── __init__.py
│   ├── storage.py          # StorageBackend abstract, LocalStorageBackend
│   ├── job_manager.py      # JobManager class
│   ├── ws_manager.py       # WebSocketManager singleton
│   └── audit.py            # AuditService class
└── ws/                     # NEW package
    ├── __init__.py
    └── routes.py           # WebSocket /ws endpoint
```

**Frontend Organization — MUST follow this structure:**
```
frontend/src/
├── App.tsx                 # UPDATE: initialize useWebSocket at root
├── hooks/
│   ├── useWebSocket.ts     # NEW: WebSocket connection hook
│   └── useJobPolling.ts    # NEW: job status polling fallback
└── stores/
    └── useWebSocketStore.ts # NEW: WebSocket connection state
```

**Job Lifecycle Flow:**
```
1. User uploads image via domain module (e.g., POST /api/v1/inspections/analyze)
   ↓
2. Route handler:
   - Saves image via StorageBackend.save(tenant_id, "quality_control", filename, file_data)
   - Creates Job via JobManager.create_job(tenant_id, user_id, "defect_detection", {image_path})
   - Returns { jobId, status: "pending" } immediately (< 100ms)
   ↓
3. Background task (FastAPI BackgroundTasks):
   - Updates Job status to "processing"
   - Loads ML model (YOLOv8, XGBoost, etc.)
   - Runs inference
   - Saves result to Job.result or Job.error
   - Updates Job status to "completed" or "failed"
   - Calls WebSocketManager.broadcast(tenant_id, "job.completed", {jobId, result})
   ↓
4. Frontend receives WebSocket event:
   - Invalidates TanStack Query key for relevant data (e.g., ["inspections"])
   - Shows toast notification
   - Auto-refetches inspection list or detail
   ↓
5. (Fallback) If WebSocket disconnected:
   - useJobPolling polls GET /api/v1/jobs/{id} every 2s until completed
```

**WebSocket Event Message Structure:**
```json
{
  "type": "job.completed",
  "payload": {
    "jobId": "abc-123-def-456",
    "jobType": "defect_detection",
    "result": {
      "inspectionId": "xyz-789",
      "qualityScore": 85,
      "defectsFound": 3
    }
  },
  "timestamp": "2026-02-14T14:30:00Z"
}
```

**Storage Path Examples:**
```
# Color Lab master sample
storage/
  00000000-0000-0000-0000-000000000001/    # tenant_id
    color_lab/
      master-sample-001.jpg

# QC inspection image
storage/
  00000000-0000-0000-0000-000000000001/
    quality_control/
      inspection-abc123.jpg

# Delay predictor (no files — no storage path)
```

### Library & Framework Requirements

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| FastAPI | Latest stable | BackgroundTasks for async job execution | Already installed. Use `BackgroundTasks` in route handlers. |
| SQLModel | 0.0.32+ | Job and AuditLog models | Already installed. Use TenantModel base for both. |
| WebSockets | (FastAPI built-in) | WebSocket endpoint | No additional install needed. |
| Python `logging` | (stdlib) | Structured JSON logging for audit | Use `logging.getLogger("audit")` with JSONFormatter. |
| TanStack Query | Latest | Job polling and cache invalidation | Already installed. |
| Zustand | Latest | WebSocket connection state | Already installed. |

**DO NOT install any new packages for this story. All dependencies are already available or part of stdlib.**

### File Structure Requirements

**Files to CREATE (new):**
- `backend/app/services/__init__.py` — Services package init
- `backend/app/services/storage.py` — StorageBackend abstract, LocalStorageBackend
- `backend/app/services/job_manager.py` — JobManager class
- `backend/app/services/ws_manager.py` — WebSocketManager singleton
- `backend/app/services/audit.py` — AuditService class
- `backend/app/modules/jobs/__init__.py` — Jobs module init
- `backend/app/modules/jobs/models.py` — Job table, JobType enum, JobStatus enum
- `backend/app/modules/jobs/schemas.py` — JobPublic, JobStatus, JobType schemas
- `backend/app/modules/jobs/routes.py` — GET /jobs/{id}, GET /jobs
- `backend/app/modules/audit/__init__.py` — Audit module init
- `backend/app/modules/audit/models.py` — AuditLog table
- `backend/app/ws/__init__.py` — WebSocket package init
- `backend/app/ws/routes.py` — WebSocket /ws endpoint
- `backend/app/alembic/versions/xxxxx_add_job_table.py` — Migration for job table
- `backend/app/alembic/versions/xxxxx_add_audit_log_table.py` — Migration for audit_log table
- `backend/storage/.gitkeep` — Git placeholder for storage directory
- `backend/tests/services/__init__.py` — Services tests init
- `backend/tests/services/test_storage.py` — Storage tests
- `backend/tests/services/test_job_manager.py` — JobManager tests
- `backend/tests/services/test_ws_manager.py` — WebSocketManager tests
- `backend/tests/services/test_audit.py` — AuditService tests
- `backend/tests/ws/__init__.py` — WebSocket tests init
- `backend/tests/ws/test_routes.py` — WebSocket endpoint tests
- `backend/tests/modules/jobs/__init__.py` — Jobs tests init
- `backend/tests/modules/jobs/test_routes.py` — Job API tests
- `frontend/src/hooks/useWebSocket.ts` — WebSocket connection hook
- `frontend/src/hooks/useJobPolling.ts` — Job polling hook
- `frontend/src/stores/useWebSocketStore.ts` — WebSocket state store

**Files to MODIFY (from Stories 1.1-1.3):**
- `backend/app/api/deps.py` — Add `get_storage()`, `get_audit_service()`
- `backend/app/api/main.py` — Register job routes, WebSocket routes
- `backend/app/core/config.py` — Add STORAGE_ROOT, STORAGE_BACKEND, audit logger config
- `backend/app/models/__init__.py` — Re-export Job, AuditLog
- `backend/tests/conftest.py` — Add job, storage, WebSocket fixtures
- `docker-compose.yml` — Add `storage/` volume mount
- `docker-compose.override.yml` — Add `storage/` volume mount for development
- `frontend/src/App.tsx` — Initialize useWebSocket at root level

**Job Table Schema:**
```sql
CREATE TABLE job (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,  -- defect_detection, color_analysis, delay_prediction, recipe_generation
    status VARCHAR(20) NOT NULL DEFAULT 'pending',  -- pending, processing, completed, failed
    input_params JSONB NOT NULL,
    result JSONB,
    error TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT ck_job_type CHECK (type IN ('defect_detection', 'color_analysis', 'delay_prediction', 'recipe_generation')),
    CONSTRAINT ck_job_status CHECK (status IN ('pending', 'processing', 'completed', 'failed'))
);
CREATE INDEX ix_job_tenant_id ON job(tenant_id);
CREATE INDEX ix_job_tenant_status ON job(tenant_id, status);
CREATE INDEX ix_job_tenant_user ON job(tenant_id, user_id);
CREATE INDEX ix_job_tenant_created ON job(tenant_id, created_at DESC);
```

**AuditLog Table Schema:**
```sql
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenant(id) ON DELETE CASCADE,
    user_id UUID REFERENCES "user"(id) ON DELETE SET NULL,  -- nullable for system actions
    action VARCHAR(100) NOT NULL,  -- e.g., "user.created", "role.assigned", "job.failed"
    resource_type VARCHAR(50) NOT NULL,  -- e.g., "user", "role", "job", "inspection"
    resource_id UUID,  -- ID of the affected resource
    details JSONB,  -- additional context
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE INDEX ix_audit_log_tenant_id ON audit_log(tenant_id);
CREATE INDEX ix_audit_log_tenant_timestamp ON audit_log(tenant_id, timestamp DESC);
CREATE INDEX ix_audit_log_tenant_user ON audit_log(tenant_id, user_id);
CREATE INDEX ix_audit_log_tenant_action ON audit_log(tenant_id, action);
```

**JobType and JobStatus Enums (SQLModel Enum pattern):**
```python
from enum import Enum

class JobType(str, Enum):
    DEFECT_DETECTION = "defect_detection"
    COLOR_ANALYSIS = "color_analysis"
    DELAY_PREDICTION = "delay_prediction"
    RECIPE_GENERATION = "recipe_generation"

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
```

**StorageBackend Interface:**
```python
from abc import ABC, abstractmethod
from pathlib import Path

class StorageBackend(ABC):
    """Abstract storage backend for file operations."""

    @abstractmethod
    def save(self, tenant_id: str, module: str, filename: str, file_data: bytes) -> str:
        """Save file to tenant-scoped path. Returns file path."""
        pass

    @abstractmethod
    def get(self, file_path: str) -> bytes:
        """Retrieve file data by path."""
        pass

    @abstractmethod
    def delete(self, file_path: str) -> bool:
        """Delete file by path. Returns True if deleted."""
        pass

    @abstractmethod
    def get_url(self, file_path: str) -> str:
        """Get URL for accessing file (local path for MVP, pre-signed URL for S3)."""
        pass

class LocalStorageBackend(StorageBackend):
    """Local filesystem storage implementation."""

    def __init__(self, storage_root: Path):
        self.storage_root = storage_root

    # Implementation methods here...
```

### Testing Requirements

**Backend Tests (Pytest):**
- `tests/services/test_storage.py` — Storage abstraction tests:
  - `test_local_storage_save_creates_tenant_directory`
  - `test_local_storage_save_returns_correct_path`
  - `test_local_storage_get_retrieves_file`
  - `test_local_storage_delete_removes_file`
  - `test_local_storage_get_url_returns_path`
  - `test_local_storage_handles_nonexistent_file`
- `tests/services/test_job_manager.py` — Job manager tests:
  - `test_create_job_returns_pending_job`
  - `test_update_job_status_to_completed_sets_timestamp`
  - `test_update_job_status_to_failed_stores_error`
  - `test_get_job_returns_job_for_tenant`
  - `test_get_job_rejects_cross_tenant_access`
  - `test_dispatch_job_calls_handler_in_background`
  - `test_job_completion_triggers_websocket_broadcast`
- `tests/services/test_ws_manager.py` — WebSocket manager tests:
  - `test_connect_adds_websocket_to_tenant_channel`
  - `test_disconnect_removes_websocket`
  - `test_broadcast_sends_to_all_tenant_websockets`
  - `test_broadcast_does_not_send_to_other_tenants`
  - `test_send_to_user_sends_only_to_user_connections`
  - `test_connection_error_auto_cleanup`
- `tests/services/test_audit.py` — Audit service tests:
  - `test_audit_log_creates_db_record`
  - `test_audit_log_writes_json_to_stdout`
  - `test_audit_log_includes_tenant_user_action_details`
  - `test_audit_log_nullable_user_for_system_actions`
- `tests/ws/test_routes.py` — WebSocket endpoint tests:
  - `test_websocket_connect_with_valid_jwt_succeeds`
  - `test_websocket_connect_with_invalid_jwt_fails`
  - `test_websocket_connect_without_token_fails`
  - `test_websocket_receives_broadcast_events`
  - `test_websocket_only_receives_own_tenant_events`
  - `test_websocket_disconnect_unregisters_connection`
- `tests/modules/jobs/test_routes.py` — Job API tests:
  - `test_get_job_returns_job_details`
  - `test_get_job_returns_404_for_nonexistent`
  - `test_get_job_returns_403_for_cross_tenant_access`
  - `test_get_job_returns_403_for_other_users_job_non_superuser`
  - `test_list_jobs_returns_user_jobs_paginated`
  - `test_list_jobs_filters_by_status`
  - `test_list_jobs_filters_by_type`

**Test Coverage Targets:**
- Storage abstraction: all methods (save, get, delete, get_url), error cases
- Job lifecycle: create → processing → completed/failed
- WebSocket: connection, disconnection, broadcast, tenant scoping, authentication
- Audit logging: DB record creation, JSON stdout, tenant scoping
- Job API: tenant scoping, user access control, pagination, filtering
- All existing tests must continue to pass (currently 95 passing)

**Frontend Tests:**
- WebSocket reconnection logic with mock connection drop and backoff verification
- Job polling hook with status changes and auto-stop when completed

### Previous Story Intelligence (Stories 1.1-1.3)

**Key Learnings from Previous Stories:**

1. **TenantModel base class:** All tenant-scoped tables inherit from `TenantModel` with `tenant_id` UUID FK. Use for Job and AuditLog.
2. **CamelModel for API schemas:** Use `CamelModel` base for all API response schemas (JobPublic, etc.). Enables automatic camelCase transformation.
3. **AppHTTPException for structured errors:** Use for 403, 404 errors with code field.
4. **Dependency chain composability:** `get_current_user()` is composable. Build `get_storage()` and `get_audit_service()` as dependencies.
5. **Alembic migration naming:** Use descriptive names like `add_job_table`, `add_audit_log_table`.
6. **Test fixtures in conftest.py:** Add `test_job`, `test_storage_backend`, `mock_websocket_manager` fixtures.
7. **Docker volume mounts:** Add `storage/` volume to both `docker-compose.yml` and `docker-compose.override.yml`.
8. **Nullable FKs for backwards compatibility:** Use nullable `user_id` in AuditLog for system-generated events.
9. **JSON fields for flexibility:** Use JSONB for `input_params`, `result`, `details` fields to avoid schema rigidity.
10. **FastAPI BackgroundTasks pattern:** Use `BackgroundTasks` in route handlers for async job execution (not Celery/ARQ for MVP).
11. **WebSocket authentication via query param:** FastAPI WebSocket doesn't support headers — use `?token={jwt}`.
12. **Exponential backoff constants:** Define `WS_RECONNECT_INITIAL = 1000`, `WS_RECONNECT_MAX = 30000`, `WS_RECONNECT_MULTIPLIER = 2`.

### Future Story Awareness

**What Story 2.1 (Master Sample Upload & Registration) will add:**
- First use of StorageBackend for master sample image upload
- First use of JobManager for color analysis background job
- First use of WebSocket for job completion notification
- Master sample upload flow: save image → create job → return job_id → background processing → WebSocket push

**What Story 3.1 (Fabric Image Upload & Defect Detection) will add:**
- QC inspection image upload via StorageBackend
- Defect detection job via JobManager (YOLOv8 inference)
- Critical defect alert generation (uses AuditService for tracking)

**What Story 4.1 (Delay Prediction Input & Results) will add:**
- Delay prediction job via JobManager (XGBoost inference, no file upload)
- Prediction result notification via WebSocket

**Design for extensibility NOW:**
- JobType enum includes all job types referenced in future stories (defect_detection, color_analysis, delay_prediction, recipe_generation)
- StorageBackend interface supports future S3 swap without changes to domain modules
- WebSocket event types are extensible (job.completed, alert.new, dashboard.refresh)
- AuditService handles both user-triggered and system-triggered events (nullable user_id)

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Data Architecture] — Storage abstraction, job tracking system, WebSocket architecture
- [Source: _bmad-output/planning-artifacts/architecture.md#Core Architectural Decisions] — Implementation sequence step 4-6: storage, job tracking, WebSocket
- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns] — WebSocket event structure, background task pattern
- [Source: _bmad-output/planning-artifacts/architecture.md#Implementation Patterns & Consistency Rules] — Service organization, error handling, JSON logging
- [Source: _bmad-output/planning-artifacts/architecture.md#Project Structure & Boundaries] — services/ directory, ws/ directory, job polling
- [Source: _bmad-output/planning-artifacts/epics.md#Story 1.8] — Story requirements, acceptance criteria, implementation notes
- [Source: _bmad-output/planning-artifacts/prd.md#Non-Functional Requirements] — NFR1 (API response times, background processing), NFR13 (audit logging)
- [Source: _bmad-output/implementation-artifacts/1-1-project-initialization-user-registration.md] — AppHTTPException, CamelModel, FastAPI patterns
- [Source: _bmad-output/implementation-artifacts/1-2-multi-tenant-data-isolation.md] — TenantModel base, tenant scoping, dependency chain
- [Source: _bmad-output/implementation-artifacts/1-3-role-based-module-access-control.md] — Dependency pattern, enum pattern, API conventions

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List
