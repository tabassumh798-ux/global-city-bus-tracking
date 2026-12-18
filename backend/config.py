"""Application configuration loaded strictly from environment variables."""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """Immutable runtime configuration for the Global City Bus backend."""

    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    PORT: int = int(os.getenv("PORT", "5000"))

    # Separate secrets so passenger tokens can NEVER verify against admin endpoints
    PASSENGER_JWT_SECRET: str = os.getenv(
        "PASSENGER_JWT_SECRET", secrets.token_urlsafe(32)
    )
    ADMIN_JWT_SECRET: str = os.getenv(
        "ADMIN_JWT_SECRET", secrets.token_urlsafe(32)
    )
    JWT_EXPIRY_HOURS: int = int(os.getenv("JWT_EXPIRY_HOURS", "24"))
    ADMIN_JWT_EXPIRY_HOURS: int = int(os.getenv("ADMIN_JWT_EXPIRY_HOURS", "8"))

    # Storage backend: 'dynamodb' or 'local'
    STORAGE_BACKEND: str = os.getenv("STORAGE_BACKEND", "local").lower()
    LOCAL_STORE_PATH: str = os.getenv(
        "LOCAL_STORE_PATH",
        os.path.join(os.path.dirname(__file__), "data", "local_store.json"),
    )

    # AWS / Boto3
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    DYNAMODB_ENDPOINT_URL: str | None = os.getenv("DYNAMODB_ENDPOINT_URL") or None
    DYNAMODB_TABLE_PREFIX: str = os.getenv("DYNAMODB_TABLE_PREFIX", "CityBus_")

    # Amazon SNS
    SNS_TOPIC_ARN: str | None = os.getenv("SNS_TOPIC_ARN") or None
    SNS_USE_MOCK: bool = os.getenv("SNS_USE_MOCK", "true").lower() == "true"

    # GPS validation & retention
    GPS_MAX_AGE_SECONDS: int = int(os.getenv("GPS_MAX_AGE_SECONDS", "300"))
    GPS_MAX_FUTURE_SKEW_SECONDS: int = int(os.getenv("GPS_MAX_FUTURE_SKEW_SECONDS", "60"))
    GPS_OUTDATED_THRESHOLD_SECONDS: int = int(os.getenv("GPS_OUTDATED_THRESHOLD_SECONDS", "180"))
    GPS_HISTORY_RETENTION_DAYS: int = int(os.getenv("GPS_HISTORY_RETENTION_DAYS", "30"))

    # Rate limits
    GPS_RATE_LIMIT_PER_MIN: int = int(os.getenv("GPS_RATE_LIMIT_PER_MIN", "120"))
    ADMIN_LOGIN_RATE_LIMIT_PER_MIN: int = int(os.getenv("ADMIN_LOGIN_RATE_LIMIT_PER_MIN", "15"))

    # CORS
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "*")
