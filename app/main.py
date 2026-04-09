"""Main application entrypoint."""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

# In production mode these middlewares are helpful
from starlette.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
# HTTPSRedirectMiddleware would cause issues locally, so we only apply it conditionally if needed,
# or handle it at the reverse proxy (nginx) level which is safer.

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.dependencies import engine, get_redis
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.utils.minio_client import minio_client

# Initialize logging before anything else
setup_logging()
logger = logging.getLogger(__name__)

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan context manager (startup/shutdown events)."""
    logger.info("Application starting up...")
    from app.utils.sarvam_client import sarvam_client

    # Verify Database connectivity and initialize tables
    try:
        from app.models.base import Base
        Base.metadata.create_all(bind=engine)
        logger.info("Database connected and tables verified/created")
    except Exception as e:
        logger.critical("Failed to connect/initialize database: %s", e)
        # We don't exit here to allow alembic migrations to run standalone if needed

    # Verify Redis connectivity
    try:
        redis_client = get_redis()
        redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.critical("Failed to connect to Redis: %s", e)

    # Verify MinIO connectivity
    if minio_client.health_check():
        logger.info("MinIO connection established")
    else:
        logger.warning("MinIO health check failed")

    if settings.SARVAM_API_KEY:
        logger.info("Sarvam AI translation enabled")
    else:
        logger.warning("SARVAM_API_KEY not set - translation will passthrough unchanged")
        
    yield

    logger.info("Application shutting down...")
    await sarvam_client.close()
    engine.dispose()
    logger.info("Database pool closed")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Survey Backend API",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# ── Middleware Stack (Order Matters!) ────────────────────────────────────────

# 1. Trusted Host (Production only)
if not settings.DEBUG and settings.ALLOWED_HOSTS != ["*"]:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)

# 2. GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 3. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.ALLOWED_METHODS,
    allow_headers=settings.ALLOWED_HEADERS,
)

# 4. Request Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next: Callable) -> Response:
    start_time = time.time()
    response = await call_next(request)
    process_time_ms = (time.time() - start_time) * 1000
    
    # Simple structured log
    logger.info(
        "Request processed",
        extra={
            "extra_fields": {
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(process_time_ms, 2),
            }
        },
    )
    return response

# 5. SlowAPI Rate Limiting Middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# ── Register custom exceptions ───────────────────────────────────────────────
register_exception_handlers(app)

# ── Base routes ──────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/", include_in_schema=False)
async def root() -> Any:
    if settings.DEBUG:
        return RedirectResponse(url="/docs")
    return {"name": settings.APP_NAME, "version": settings.APP_VERSION}

# ── Include V1 Router ────────────────────────────────────────────────────────
app.include_router(api_router, prefix=settings.API_V1_PREFIX)
from fastapi.staticfiles import StaticFiles
app.mount(
    "/test-ui",
    StaticFiles(directory=Path(__file__).resolve().parents[2] / "frontend", html=True),
    name="test-ui",
)
