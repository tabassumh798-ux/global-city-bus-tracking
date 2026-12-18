"""Health check and system metadata endpoints."""
from __future__ import annotations

from flask import Blueprint, jsonify

from config import Config
from services.geo_service import utc_now_iso


def create_health_bp(config: Config) -> Blueprint:
    bp = Blueprint("health", __name__, url_prefix="/api")

    @bp.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "service": "Global City Bus Route Tracking & Smart Transport API",
                "storage_backend": config.STORAGE_BACKEND,
                "sns_mode": "mock" if config.SNS_USE_MOCK else "aws_sns",
                "timestamp_utc": utc_now_iso(),
            }
        )

    return bp
