"""Database-compatible custom column types."""

from __future__ import annotations

from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

JSON_VARIANT = JSON().with_variant(JSONB, "postgresql")
STRING_ARRAY_VARIANT = JSON().with_variant(ARRAY(JSON), "postgresql")
