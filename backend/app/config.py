"""Application configuration for FinFlow.

These settings centralize environment-specific behavior so the app factory
can stay deterministic and tests can swap databases without touching runtime
code paths.
"""

from __future__ import annotations

import os


class BaseConfig:
    """Shared defaults keep environments aligned unless they intentionally differ."""

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-in-prod")
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")


class DevelopmentConfig(BaseConfig):
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "mysql+pymysql://root:123456789@localhost:3306/finflow?charset=utf8mb4"
    )
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 280,
        "pool_pre_ping": True,
        "connect_args": {"charset": "utf8mb4"},
    }


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    SECRET_KEY = "test-secret"
    ANTHROPIC_API_KEY = ""


class ProductionConfig(BaseConfig):
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "mysql+pymysql://root:password@localhost:3306/finflow?charset=utf8mb4"
    )
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 280,
        "pool_pre_ping": True,
        "connect_args": {"charset": "utf8mb4"},
    }


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
