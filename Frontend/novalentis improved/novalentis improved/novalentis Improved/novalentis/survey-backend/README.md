# Survey Backend Application

High-performance backend for the Survey Mobile Application and Web Dashboard.

## Features
- **FastAPI** for high performance async routing
- **PostgreSQL / SQLAlchemy 2.0** for data persistence
- **Redis** for token blacklisting and dashboard caching
- **MinIO** for scalable object storage (images, video, documents)
- **Role-Based Access Control (RBAC)** applied via thin dependency injection
- **Offline-First Support**: Dedicated `/sync-batch` endpoint with savepoint isolation
- **Versioned Surveys**: Non-destructive survey editing

## Quick Start

1. **Environment Setup**
   ```bash
   cp .env.example .env
   # Edit .env with your secrets
   ```

2. **Run with Docker Compose** (Recommended)
   ```bash
   docker-compose up -d --build
   ```

3. **Database Migrations**
   ```bash
   # If running locally without docker
   alembic upgrade head
   ```

## Development
- API Docs: `http://localhost:8000/docs`
- Run Tests: `pytest`

## Architecture Rules enforced in this codebase
1. **Thin Routes**: Controllers only handle HTTP translation and validation.
2. **Service Layer**: Owns all business logic, ownership checks, and workflow transitions.
3. **Repository Layer**: Owns *all* database queries and SQLAlchemy specifics.
4. **Soft Deletes Only**: No data is ever truly deleted (is_deleted flags only).
5. **Idempotency**: All mobile syncs use client-generated `sync_id` to prevent duplicate submissions safely.
