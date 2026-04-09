# Survey Backend Documentation

## 1. Purpose and Scope

This document explains the backend implementation inside `survey-backend/` in detail. It is based on the current codebase, not only on the intended architecture described in the project README.

The backend powers a survey collection platform with:

- role-based user management
- survey design and versioning
- survey assignment to field users
- response submission and offline batch sync
- approval and rejection workflow
- media upload to object storage
- analytics and export endpoints
- translation and transliteration support

The application is built primarily as a layered FastAPI service with SQLAlchemy-based persistence, Redis-backed caching/token state, MinIO-backed file storage, and Sarvam-backed translation features.

## 2. Backend Location and Top-Level Structure

Backend root:

- `survey-backend/`

Key folders:

- `app/main.py`: FastAPI application entrypoint
- `app/api/v1/`: HTTP route layer
- `app/core/`: configuration, dependencies, security, exceptions, logging
- `app/models/`: SQLAlchemy ORM models
- `app/repositories/`: persistence/query layer
- `app/services/`: business logic layer
- `app/schemas/`: request and response contracts
- `app/utils/`: MinIO, translation client, export helpers, validation utilities
- `tests/`: pytest test suite
- `docker-compose.yml`: local infrastructure
- `Dockerfile`: container image build

## 3. Technology Stack

Core framework and runtime:

- FastAPI
- Uvicorn
- Pydantic v2
- SQLAlchemy 2.x

Persistence and state:

- PostgreSQL is the intended primary database in `.env.example`
- SQLite is also present locally via `survey.db`
- Redis is used for token blacklisting, OTP storage, dashboard/filter caching, and translation caching

Storage and integrations:

- MinIO for object storage
- Sarvam AI API for translation, language detection, and transliteration

Supporting libraries:

- `python-jose` for JWT
- `passlib[bcrypt]` for password hashing
- `slowapi` for rate limiting
- `openpyxl` and `csv` utilities for exports
- `httpx` for Sarvam API calls

## 4. High-Level Architecture

The backend follows a layered architecture:

1. API routes receive HTTP requests.
2. Dependencies inject authenticated user, DB session, Redis client, pagination, and RBAC checks.
3. Services apply business rules and orchestration.
4. Repositories perform database reads/writes.
5. Utilities connect to external systems like Redis, MinIO, and Sarvam.

### Architecture Diagram

```mermaid
flowchart TD
    A[Clients\nWeb Dashboard / Mobile App / Test UI] --> B[FastAPI App\napp/main.py]
    B --> C[Middleware Layer\nCORS / GZip / Logging / Rate Limit / Trusted Hosts]
    C --> D[API Routers\napp/api/v1]
    D --> E[Dependency Layer\nDB / Redis / Auth / RBAC / Pagination]
    D --> F[Service Layer\nBusiness Rules and Workflows]
    F --> G[Repository Layer\nSQLAlchemy Queries]
    G --> H[(Primary Database\nPostgreSQL intended)]
    F --> I[(Redis)\nBlacklist / OTP / Cache]
    F --> J[(MinIO)\nMedia Objects]
    F --> K[Sarvam API\nTranslation / Detection / Transliteration]

    H --> L[Models\nusers, surveys, responses, approvals, regions, agencies]
    D --> M[Schemas\nRequest and Response Contracts]
```

## 5. Application Bootstrap and Runtime Behavior

`app/main.py` is the runtime entrypoint.

At startup the application:

- initializes logging
- configures a global rate limiter
- attempts to create/verify database tables using `Base.metadata.create_all(bind=engine)`
- checks Redis connectivity with `ping()`
- checks MinIO connectivity using `minio_client.health_check()`
- logs whether Sarvam translation is enabled

At shutdown the application:

- closes the Sarvam `httpx.AsyncClient`
- disposes the SQLAlchemy engine

Mounted routes:

- `/health`
- `/`
- `/api/v1/...`
- `/test-ui` serving the local frontend directory as static files

Middleware stack order:

1. `TrustedHostMiddleware` in non-debug production-like mode
2. `GZipMiddleware`
3. `CORSMiddleware`
4. custom request logging middleware
5. `SlowAPIMiddleware`

## 6. Configuration Model

Configuration is centralized in `app/core/config.py` using `BaseSettings`.

Important configuration groups:

- Application: app name, version, debug mode, environment, API prefix
- Authentication: JWT secrets, algorithm, token TTLs, OTP TTL, bcrypt rounds
- Database: URL and pool settings
- Redis: URL and blacklist TTL
- MinIO: endpoint, credentials, bucket, signed URL expiry, file size limits
- CORS: origins, methods, headers, hosts
- Rate limiting: general and auth-specific rate limits
- Logging: level and format
- Observability/integrations: Sentry DSN, Sarvam API config, supported languages

Infrastructure expectation from `.env.example`:

- PostgreSQL at `localhost:5432`
- Redis at `localhost:6379`
- MinIO at `localhost:9000`

## 7. Layer-by-Layer Design

### 7.1 API Layer

Location:

- `app/api/v1/`

Responsibilities:

- expose HTTP endpoints
- parse request bodies and query params
- enforce route-level role restrictions
- delegate to services
- wrap output in standard response envelopes
- convert ORM/service results into schema objects

Routers registered in `app/api/v1/router.py`:

- `/auth`
- `/users`
- `/surveys`
- `/surveys/{survey_id}/questions`
- `/responses`
- `/approvals`
- `/media`
- `/analytics`
- `/system`
- `/translation`

### 7.2 Dependency Layer

Location:

- `app/core/dependencies.py`

Responsibilities:

- create SQLAlchemy engine and session factory
- provide `get_db()` session dependency
- provide singleton Redis client via `get_redis()`
- provide OAuth2 token extraction
- load current authenticated user
- enforce role checks with `require_role()`
- provide pagination params
- expose MinIO client dependency

Authentication dependency flow:

1. extract bearer token from `OAuth2PasswordBearer`
2. verify JWT
3. check Redis blacklist using JWT `jti`
4. load user from database
5. ensure user exists and is active

### 7.3 Service Layer

Location:

- `app/services/`

Responsibilities:

- all business rules
- workflow enforcement
- assignment checks
- versioning logic
- approval transitions
- batch sync orchestration
- caching strategies
- integration with MinIO and Sarvam

### 7.4 Repository Layer

Location:

- `app/repositories/`

Responsibilities:

- isolate SQLAlchemy query logic
- centralize filtering and eager loading
- encapsulate list/filter/query patterns
- support reusable persistence methods

The base repository automatically filters soft-deleted records for models that define `is_deleted`.

### 7.5 Schema Layer

Location:

- `app/schemas/`

Responsibilities:

- request validation
- response serialization
- envelope consistency
- pagination metadata

## 8. Domain Model and Data Ownership

The backend models represent six major domain areas:

1. Identity and access
2. Geography and organizations
3. Survey authoring
4. Survey assignment
5. Response capture
6. Review and analytics

### Domain Relationship Diagram

```mermaid
erDiagram
    ROLE ||--o{ USER : has
    REGION ||--o{ USER : scoped_to
    AGENCY ||--o{ USER : belongs_to

    USER ||--o{ SURVEY : creates
    SURVEY ||--o{ QUESTION : contains
    QUESTION ||--o{ QUESTION_OPTION : has
    SURVEY ||--o{ SURVEY_ASSIGNMENT : assigned_as
    USER ||--o{ SURVEY_ASSIGNMENT : assigned_to
    USER ||--o{ SURVEY_ASSIGNMENT : assigned_by

    SURVEY ||--o{ RESPONSE : receives
    USER ||--o{ RESPONSE : submits
    RESPONSE ||--o{ RESPONSE_ANSWER : contains
    QUESTION ||--o{ RESPONSE_ANSWER : answers
    RESPONSE ||--o{ MEDIA : attaches
    USER ||--o{ MEDIA : uploads

    RESPONSE ||--o{ APPROVAL : reviewed_by_history
    USER ||--o{ APPROVAL : performs
```

## 9. Detailed Data Model

### 9.1 Roles

Model:

- `app/models/user.py -> Role`

Fields:

- `id`
- `role_name`
- `permissions`
- `description`
- timestamps

Supported role names:

- `super_admin`
- `admin_a`
- `admin_b`
- `supervisor`
- `surveyor`
- `agency`

Purpose:

- drives route authorization
- scopes administrative actions
- constrains user creation and visibility rules

### 9.2 Users

Model:

- `app/models/user.py -> User`

Key fields:

- identity: `id`, `name`, `email`, `phone`
- auth: `password_hash`
- org scope: `role_id`, `region_id`, `agency_id`
- lifecycle: `status`, `is_deleted`, `deleted_at`
- activity: `last_login_at`, `device_token`
- timestamps

Important rules:

- email and phone are unique
- only active users may authenticate
- soft delete is used for deactivation

### 9.3 Regions

Model:

- `app/models/region.py -> Region`

Fields:

- `id`
- `name`
- `code`
- `parent_region_id`
- `boundary_geojson`
- timestamps

Purpose:

- hierarchical geographic scoping
- regional authorization for `admin_b` and `supervisor`
- analytics grouping

### 9.4 Agencies

Model:

- `app/models/region.py -> Agency`

Fields:

- `id`
- `name`
- `contact_email`
- `contact_phone`
- `status`
- soft delete fields
- timestamps

### 9.5 Surveys

Model:

- `app/models/survey.py -> Survey`

Fields:

- `id`
- `title`
- `description`
- `created_by`
- `status`: `draft`, `active`, `archived`
- `version`
- `parent_survey_id`
- soft delete fields
- timestamps

Important design choice:

- survey updates are versioned, not overwritten in place
- a new survey row is created with `version + 1`
- the previous version is marked `archived`

### 9.6 Questions

Models:

- `app/models/survey.py -> Question`
- `app/models/survey.py -> QuestionOption`

Question fields:

- `survey_id`
- `question_text`
- `type`
- `required`
- `order_index`
- `linked_question_id`
- `trigger_value`
- `metadata`

Supported question types:

- `mcq_single`
- `mcq_multi`
- `text_short`
- `text_long`
- `likert`
- `matrix`
- `dichotomous`
- `photo`
- `video`
- `document`
- `geo_auto`

Question option fields:

- `question_id`
- `option_text`
- `order_index`
- `value`

Conditional logic support:

- `linked_question_id` and `trigger_value` allow question branching logic

### 9.7 Survey Assignments

Model:

- `app/models/survey.py -> SurveyAssignment`

Fields:

- `survey_id`
- `assigned_to`
- `assigned_by`
- `assignment_type`
- `status`
- `due_date`
- timestamps

Uniqueness rule:

- unique constraint on `(survey_id, assigned_to)`

Assignment types:

- `direct`
- `supervisor_group`

Statuses:

- `active`
- `completed`
- `expired`

### 9.8 Responses

Models:

- `app/models/response.py -> Response`
- `app/models/response.py -> ResponseAnswer`

Response fields:

- `survey_id`
- `user_id`
- `status`: `draft`, `submitted`, `approved`, `rejected`
- `latitude`, `longitude`
- `captured_at`
- `server_received_at`
- `sync_id`
- `sync_status`: `pending`, `synced`
- `device_info`
- `survey_version`
- timestamps

Important design features:

- `sync_id` is unique and supports idempotent mobile sync
- `server_received_at` records backend receipt time
- survey version is stored with each response

Response answer fields:

- `response_id`
- `question_id`
- `answer_text`
- `answer_options`
- `answer_numeric`
- `answer_json`
- `answer_file_url`

This answer model supports:

- text answers
- numeric answers
- selected options
- structured JSON answers
- externally stored file references

### 9.9 Media

Model:

- `app/models/response.py -> Media`

Fields:

- `response_id`
- `answer_id`
- `file_url`
- `file_type`
- `file_name`
- `file_size_kb`
- `mime_type`
- `uploaded_by`
- timestamps

Purpose:

- store metadata for files uploaded to MinIO
- associate uploaded assets with a response and optionally a specific answer

### 9.10 Approvals

Model:

- `app/models/approval.py -> Approval`

Fields:

- `response_id`
- `reviewed_by`
- `action`: `approved`, `rejected`
- `remarks`
- `reviewed_at`
- timestamps

Purpose:

- audit trail for review actions
- workflow transition record for moderation

## 10. API Surface by Domain

All API routes are mounted under:

- `/api/v1`

### 10.1 Authentication API

Base path:

- `/api/v1/auth`

Endpoints:

- `POST /login`
- `POST /refresh`
- `POST /logout`
- `POST /password/reset-request`
- `POST /password/verify-otp`
- `PUT /password/change`

Behavior summary:

- login accepts email or phone plus password
- refresh verifies refresh token and reissues access token
- logout blacklists access token and attempts to blacklist refresh token
- password reset uses Redis-stored OTP

### 10.2 Users API

Base path:

- `/api/v1/users`

Endpoints:

- `POST /bootstrap-super-admin`
- `GET /`
- `GET /admins`
- `POST /admins`
- `POST /`
- `POST /bulk-create`
- `GET /me`
- `GET /{user_id}`
- `PUT /{user_id}`
- `DELETE /{user_id}`
- `GET /{user_id}/assignments`

Behavior summary:

- first super admin can be bootstrapped without existing auth
- general user management is mainly for `super_admin` and `admin_a`
- `admin_a` is restricted from viewing/managing peer `admin_a` or `super_admin` users

### 10.3 Surveys API

Base path:

- `/api/v1/surveys`

Endpoints:

- `POST /`
- `GET /`
- `GET /assigned/me`
- `GET /{survey_id}`
- `PUT /{survey_id}`
- `DELETE /{survey_id}`
- `GET /{survey_id}/versions`
- `POST /{survey_id}/assign`
- `GET /{survey_id}/assignments`
- `GET /{survey_id}/responses/summary`

Behavior summary:

- survey creation supports inline question creation
- updating a survey creates a new survey version
- assignment is deduplicated at the DB level
- surveyors use `/assigned/me` to fetch active assigned surveys

### 10.4 Questions API

Base path:

- `/api/v1/surveys/{survey_id}/questions`

Endpoints:

- `POST /`
- `GET /`
- `PUT /reorder`
- `PUT /{question_id}`
- `DELETE /{question_id}`

Behavior summary:

- questions can only be mutated while survey status is `draft`
- question order is stored via `order_index`

### 10.5 Responses API

Base path:

- `/api/v1/responses`

Endpoints:

- `POST /`
- `POST /sync-batch`
- `GET /`
- `GET /me`
- `GET /{response_id}`
- `PATCH /{response_id}`

Behavior summary:

- `POST /` submits one response
- `POST /sync-batch` supports mobile offline sync in batches up to 50
- only assigned surveyors may submit responses
- rejected responses can be edited and resubmitted by the original surveyor

### 10.6 Approvals API

Base path:

- `/api/v1/approvals`

Endpoints:

- `GET /pending`
- `POST /{response_id}/approve`
- `POST /{response_id}/reject`
- `GET /{response_id}/history`

Behavior summary:

- approval queue is response-driven, filtering `submitted` responses
- `admin_b` and `supervisor` are region-scoped
- rejections require remarks of at least 10 characters

### 10.7 Media API

Base path:

- `/api/v1/media`

Endpoints:

- `POST /upload`
- `GET /{media_id}/url`

Behavior summary:

- surveyor uploads are validated by MIME type and size
- file bytes are stored in MinIO
- metadata is stored in `media`
- viewing uses signed URLs

### 10.8 Analytics API

Base path:

- `/api/v1/analytics`

Endpoints:

- `GET /dashboard`
- `GET /gis`
- `GET /filters`
- `GET /export/excel`
- `GET /export/csv`
- `GET /ai-insights`

Behavior summary:

- dashboard stats and filter values are cached in Redis
- GIS endpoint exposes mappable response points
- exports flatten dynamic answer sets into tabular format
- AI insights is currently a stub

### 10.9 System API

Base path:

- `/api/v1/system`

Endpoints:

- `GET /roles`
- `PUT /roles/{role_id}`
- `GET /regions`
- `POST /regions`
- `GET /agencies`
- `POST /agencies`
- `PUT /agencies/{agency_id}`

Behavior summary:

- primarily super-admin configuration endpoints
- mixes repository-based and direct ORM access

### 10.10 Translation API

Base path:

- `/api/v1/translation`

Endpoints:

- `GET /languages`
- `POST /translate`
- `POST /translate/batch`
- `POST /detect`
- `POST /transliterate`
- `GET /surveys/{survey_id}/translate`
- `POST /responses/{response_id}/translate-answers`

Behavior summary:

- supports direct text translation
- supports batch translation
- supports language detection and transliteration
- can translate survey definitions and open-ended response answers

## 11. Request/Response Contract Pattern

The backend uses standardized envelopes defined in `app/schemas/common.py`.

Success response:

```json
{
  "success": true,
  "data": {}
}
```

Paginated response:

```json
{
  "success": true,
  "data": [],
  "meta": {
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5
  }
}
```

Error response:

```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "Permission denied",
    "details": null
  },
  "timestamp": "2026-04-08T00:00:00+00:00"
}
```

## 12. Authentication and Authorization Flow

### Authentication Components

Files:

- `app/core/security.py`
- `app/core/dependencies.py`
- `app/services/auth_service.py`

Mechanisms:

- bcrypt password hashing via `passlib`
- JWT access tokens
- JWT refresh tokens with separate secret
- Redis-backed blacklist by JWT `jti`
- OTP-based password reset via Redis

### Access Token Contents

The token payload typically includes:

- `sub`: user ID
- `role`: role name
- `exp`
- `iat`
- `jti`
- `type`

### RBAC Model

Route-level authorization is implemented using:

- `require_role(...)`
- `get_current_user()`

Service-level authorization adds finer checks such as:

- role creation matrix
- region scoping for `admin_b` and `supervisor`
- ownership checks for surveyors viewing/editing responses

### Auth Data Flow Diagram

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Auth Route
    participant S as Auth Service
    participant U as UserRepository
    participant DB as Database
    participant REDIS as Redis

    C->>R: POST /api/v1/auth/login
    R->>S: login(email_or_phone, password)
    S->>U: get_by_email_or_phone()
    U->>DB: query users
    DB-->>U: user row
    U-->>S: user
    S->>S: verify password
    S->>DB: update last_login_at
    S->>S: create access + refresh tokens
    S-->>R: token payload
    R-->>C: success envelope

    C->>R: later request with bearer token
    R->>REDIS: check blacklist by jti
    R->>DB: load active user
    R-->>C: allow or reject request
```

## 13. Survey Lifecycle

### 13.1 Creation

Implemented in:

- `app/services/survey_service.py -> create_survey`

Flow:

1. create survey row with version `1`
2. create any inline questions and options
3. commit
4. reload survey with questions

### 13.2 Draft Editing

Question mutation rules:

- add/update/delete/reorder are only allowed when survey status is `draft`

### 13.3 Versioning

Implemented in:

- `app/services/survey_service.py -> update_survey`

Flow:

1. load old survey and questions
2. create a new survey row
3. increment version
4. copy all questions and options
5. remap linked question IDs in a second pass
6. archive old survey
7. commit and return new version

This is a non-destructive versioning strategy.

### 13.4 Assignment

Implemented in:

- `app/services/survey_service.py -> assign_survey`

Flow:

1. validate survey existence
2. iterate assignee IDs
3. perform PostgreSQL `insert(...).on_conflict_do_nothing(...)`
4. count assigned vs skipped duplicates
5. commit
6. return assignment summary

## 14. Response Submission Lifecycle

### 14.1 Single Submission

Implemented in:

- `app/services/response_service.py -> submit_response`

Business rules:

- user must have an active assignment for the survey
- `sync_id` must be unique; duplicates return the existing response
- status is set to `submitted`
- sync status is set to `synced`
- `server_received_at` is populated

Flow:

1. check assignment
2. check idempotency using `sync_id`
3. create response
4. bulk insert answers
5. commit
6. return detailed response

### 14.2 Offline Batch Sync

Implemented in:

- `app/services/response_service.py -> sync_batch_proper`

Key behavior:

- max request size is 50 responses
- each response is processed independently in `db.begin_nested()`
- duplicates are reported instead of failing the batch
- unassigned submissions become per-item errors
- overall batch can partially succeed

This is one of the most important backend workflows because it enables offline-first mobile sync with partial failure isolation.

### Response Submission Data Flow Diagram

```mermaid
flowchart TD
    A[Surveyor Mobile App] --> B[POST /api/v1/responses or /sync-batch]
    B --> C[Route Auth + Role Check]
    C --> D[Response Service]
    D --> E[SurveyAssignmentRepository]
    E --> F[(Database)]
    D --> G[ResponseRepository]
    G --> F
    D --> H{sync_id already exists?}
    H -- Yes --> I[Return existing response / duplicate result]
    H -- No --> J[Create response row]
    J --> K[Create response answers]
    K --> L[Commit transaction]
    L --> M[Return response or batch result]
```

## 15. Approval Workflow

Implemented in:

- `app/services/approval_service.py`

States involved:

- input state: `submitted`
- output state: `approved` or `rejected`

Rules:

- only `submitted` responses can be approved or rejected
- rejection requires remarks with minimum length
- approval history is stored in the `approvals` table
- surveyor can later edit a rejected response and resubmit it

Review flow:

1. fetch response
2. validate current status
3. update response status
4. create approval row
5. commit

## 16. Media Upload Flow

Implemented in:

- `app/services/media_service.py`
- `app/utils/minio_client.py`

Supported upload categories:

- image
- video
- PDF document

Validation:

- MIME type inspection
- size check against config

Storage flow:

1. route receives multipart file
2. service infers file category
3. service validates size
4. generate object path under `<response_id>/<uuid>.<ext>`
5. upload raw bytes to MinIO bucket
6. insert media metadata row in database
7. commit

Signed URL flow:

1. load media row by ID
2. ask MinIO for presigned GET URL
3. return URL plus expiry

## 17. Analytics and Export Flow

Implemented in:

- `app/services/analytics_service.py`
- `app/repositories/response_repo.py`
- `app/utils/csv_export.py`
- `app/utils/excel_export.py`

Dashboard features:

- total counts by status
- today's responses
- by-region aggregation
- by-surveyor aggregation
- completion rate
- approval rate

Caching:

- dashboard stats cached in Redis for 60 seconds
- filter options cached for 300 seconds

GIS endpoint:

- returns lat/long response points
- defaults to approved status when status not provided

Export behavior:

- dynamically derives column headers from question text
- flattens answers into CSV or Excel rows
- includes core response metadata plus answer columns

## 18. Translation Flow

Implemented in:

- `app/services/translation_service.py`
- `app/utils/sarvam_client.py`

Capabilities:

- translate text
- translate batches
- detect language
- transliterate text
- translate survey definitions
- translate open-ended response answers

Caching strategy:

- translation cache key is SHA-256 based on source language, target language, and text
- translated survey payloads are cached separately
- Redis TTL uses `SARVAM_TRANSLATION_CACHE_TTL`

Behavior when Sarvam is not configured:

- translation methods fall back to passthrough behavior
- language detection falls back to default source language

### Translation Data Flow Diagram

```mermaid
flowchart LR
    A[Client] --> B[Translation Route]
    B --> C[Translation Service]
    C --> D[(Redis Cache)]
    D -- Cache Hit --> E[Return cached translation]
    D -- Cache Miss --> F[Sarvam Client]
    F --> G[Sarvam API]
    G --> F
    F --> C
    C --> D
    C --> E
    E --> A
```

## 19. Repository Responsibilities in Detail

### Base Repository

File:

- `app/repositories/base_repo.py`

Provides:

- `get_by_id`
- `get_all`
- `create`
- `update`
- `soft_delete`

Soft delete behavior:

- if model has `is_deleted`, base queries automatically exclude deleted rows

### User Repository

Adds:

- lookup by email
- lookup by phone
- lookup by email or phone
- user listing with search/filter
- uniqueness checks

### Survey Repository

Adds:

- survey list filtering
- eager loading of survey questions/options
- version history traversal
- assigned survey lookup

### Question Repository

Adds:

- survey question listing
- options eager loading
- bulk order updates
- question + options creation

### Response Repository

Adds:

- detail loading with answers, media, approval, survey, user
- list filtering by survey, user, region, status, dates, search
- pending approval queue
- answer deletion/recreation
- analytics aggregations
- GIS extraction
- export dataset retrieval

### Approval Repository

Adds:

- lookup by response
- full approval history

### Media Repository

Adds:

- typed media lookup
- list by response

## 20. Error Handling Strategy

Implemented in:

- `app/core/exceptions.py`

Custom exception types:

- `AuthenticationError`
- `PermissionDeniedError`
- `ResourceNotFoundError`
- `DuplicateResourceError`
- `ValidationError`
- `BusinessRuleError`
- `StorageError`

System behavior:

- domain errors are converted into consistent JSON envelopes
- `404` and `500` also have standardized handlers

## 21. Logging, Rate Limiting, and Observability

Logging:

- initialized by `app/core/logging.py`
- request logs include method, path, status code, and duration

Rate limiting:

- global default rate limit uses `RATE_LIMIT_PER_MINUTE`
- enforced with SlowAPI middleware

Sentry:

- configuration field exists
- this codebase currently emphasizes config presence more than explicit Sentry wiring in the inspected files

## 22. Infrastructure and Deployment

### Docker Compose Services

Defined in:

- `docker-compose.yml`

Services:

- `app`
- `postgres`
- `redis`
- `minio`

Volumes:

- `pgdata`
- `redisdata`
- `miniodata`

### Container Runtime

Defined in:

- `Dockerfile`

Behavior:

- starts from `python:3.12-slim`
- installs requirements
- copies project files
- runs Uvicorn with 4 workers on port 8000

## 23. Testing Strategy

Test location:

- `tests/`

Observed test coverage areas:

- authentication
- users
- surveys
- questions
- responses
- response sync
- approvals
- translation

Test infrastructure:

- in-memory SQLite database
- `fakeredis` for Redis simulation
- FastAPI `TestClient`

The sync tests specifically validate that unassigned batch items return per-item errors without crashing the whole batch.

## 24. Actual Runtime Data Flow End-to-End

This is the main system-wide flow from request ingress to stored business data.

### End-to-End Data Flow Diagram

```mermaid
flowchart TD
    A[Client Request] --> B[FastAPI Entry]
    B --> C[Middleware\nCORS, GZip, Logging, Rate Limit]
    C --> D[Router Endpoint]
    D --> E[Dependencies\nAuth, DB, Redis, RBAC, Pagination]
    E --> F[Service Layer]
    F --> G[Repository Layer]
    G --> H[(Database)]

    F --> I[(Redis)]
    F --> J[(MinIO)]
    F --> K[Sarvam API]

    H --> L[ORM Models]
    L --> M[Schema Serialization]
    M --> N[Response Envelope]
    N --> O[Client Response]
```

## 25. Important Implementation Notes

These notes are useful for anyone maintaining or extending the backend.

- The codebase is strongly layered, but some system endpoints still use direct ORM queries instead of repositories.
- Startup uses `Base.metadata.create_all(...)`, so runtime table creation is happening in-app even though the README also mentions Alembic migrations.
- Survey updates are implemented as full version clones rather than in-place edits.
- Offline sync is correctly isolated per item using nested transactions.
- Redis is used for multiple concerns: auth token revocation, OTP reset, analytics cache, and translation cache.
- File storage metadata lives in the DB while actual file bytes live in MinIO.
- Route handlers frequently use `run_in_executor()` to avoid blocking the event loop with synchronous DB or crypto work.
- Soft delete is implemented for users, surveys, and agencies through the shared base repository, but not every domain entity uses soft deletion.

## 26. Suggested Reading Order for New Backend Contributors

If someone is onboarding to this backend, the best reading order is:

1. `app/main.py`
2. `app/core/config.py`
3. `app/core/dependencies.py`
4. `app/api/v1/router.py`
5. `app/models/`
6. `app/services/response_service.py`
7. `app/services/survey_service.py`
8. `app/services/auth_service.py`
9. `app/repositories/response_repo.py`
10. `tests/`

## 27. File Index

Core runtime:

- `app/main.py`
- `app/core/config.py`
- `app/core/dependencies.py`
- `app/core/security.py`
- `app/core/exceptions.py`

API routers:

- `app/api/v1/auth.py`
- `app/api/v1/users.py`
- `app/api/v1/surveys.py`
- `app/api/v1/questions.py`
- `app/api/v1/responses.py`
- `app/api/v1/approvals.py`
- `app/api/v1/media.py`
- `app/api/v1/analytics.py`
- `app/api/v1/system.py`
- `app/api/v1/translation.py`

Business services:

- `app/services/auth_service.py`
- `app/services/user_service.py`
- `app/services/survey_service.py`
- `app/services/question_service.py`
- `app/services/response_service.py`
- `app/services/approval_service.py`
- `app/services/media_service.py`
- `app/services/analytics_service.py`
- `app/services/translation_service.py`

Persistence:

- `app/repositories/base_repo.py`
- `app/repositories/user_repo.py`
- `app/repositories/survey_repo.py`
- `app/repositories/question_repo.py`
- `app/repositories/response_repo.py`
- `app/repositories/approval_repo.py`
- `app/repositories/media_repo.py`

Utilities:

- `app/utils/minio_client.py`
- `app/utils/sarvam_client.py`
- `app/utils/csv_export.py`
- `app/utils/excel_export.py`

## 28. Summary

This backend is a role-aware survey operations platform with a clear layered design:

- FastAPI handles the HTTP surface
- dependencies manage auth, RBAC, DB, and Redis access
- services enforce business workflows
- repositories isolate SQLAlchemy query logic
- PostgreSQL/SQLite, Redis, MinIO, and Sarvam together support persistence, state, storage, and language workflows

The most important business flows in the current implementation are:

- secure login and token-based access
- survey authoring with version cloning
- assignment-gated response submission
- nested-transaction offline batch sync
- approval/rejection review workflow
- export and analytics generation
- cache-backed translation services
