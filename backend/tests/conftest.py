"""Pytest fixtures and environment defaults."""

import os

os.environ.setdefault("ADMIN_API_TOKEN", "test-admin-token")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://geo:geo@localhost:5432/geo_news_test")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
