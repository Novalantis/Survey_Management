"""Application configuration – all values from environment / .env file."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # ── Application ──────────────────────────────────────────────────────
    APP_NAME: str = "Survey Backend API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"  # development | staging | production

    # ── Authentication ───────────────────────────────────────────────────
    SECRET_KEY: str  # required – fail fast
    REFRESH_SECRET_KEY: str  # separate secret for refresh tokens
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    OTP_EXPIRE_MINUTES: int = 10
    BCRYPT_ROUNDS: int = 12
    DEFAULT_PUBLIC_ROLE_ID: int = 5

    # ── Database ─────────────────────────────────────────────────────────
    DATABASE_URL: str  # required
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 40
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600

    # ── Redis ────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_TOKEN_BLACKLIST_TTL: int = 604800  # 7 days

    # ── MinIO ────────────────────────────────────────────────────────────
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_BUCKET_NAME: str = "survey-media"
    MINIO_SECURE: bool = False
    MAX_PHOTO_SIZE_MB: int = 10
    MAX_VIDEO_SIZE_MB: int = 50
    MAX_DOCUMENT_SIZE_MB: int = 20
    SIGNED_URL_EXPIRY_SECONDS: int = 900  # 15 minutes

    # ── CORS ─────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8080"]
    ALLOWED_METHODS: list[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    ALLOWED_HEADERS: list[str] = ["*"]
    ALLOWED_HOSTS: list[str] = ["*"]

    # ── Rate Limiting ────────────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 100
    AUTH_RATE_LIMIT_PER_MINUTE: int = 10

    # ── Pagination ───────────────────────────────────────────────────────
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # ── Logging ──────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json | text

    # ── Sentry (optional) ────────────────────────────────────────────────
    SENTRY_DSN: str = ""
    SARVAM_API_KEY: str = ""
    SARVAM_BASE_URL: str = "https://api.sarvam.ai"
    SARVAM_DEFAULT_SOURCE: str = "en-IN"
    SARVAM_TRANSLATION_MODE: str = "formal"
    SARVAM_SPEAKER_GENDER: str = "Female"
    SARVAM_TRANSLATION_CACHE_TTL: int = 86400
    SUPPORTED_LANGUAGES: list[str] = [
        "en-IN",
        "hi-IN",
        "bn-IN",
        "gu-IN",
        "kn-IN",
        "ml-IN",
        "mr-IN",
        "od-IN",
        "pa-IN",
        "ta-IN",
        "te-IN",
    ]


settings = Settings()  # type: ignore[call-arg]
