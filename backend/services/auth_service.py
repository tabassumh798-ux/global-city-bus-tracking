"""Separate Passenger & Admin authentication, JWT handling, and RBAC enforcement."""
from __future__ import annotations

import datetime as dt
import threading
import uuid
from functools import wraps
from typing import Any

import jwt
from flask import g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config

ADMIN_ROLES = ("Super Admin", "Transport Admin", "GPS Operator")

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "Super Admin": {"*"},
    "Transport Admin": {
        "dashboard:read",
        "buses:read",
        "buses:write",
        "routes:read",
        "routes:write",
        "schedules:read",
        "schedules:write",
        "notifications:read",
        "notifications:write",
        "gps:read",
    },
    "GPS Operator": {
        "dashboard:read",
        "buses:read",
        "routes:read",
        "gps:read",
        "gps:write",
        "devices:read",
        "devices:write",
    },
}


class TokenRevocationList:
    """Thread-safe JTI revocation store for admin/passenger logout."""

    def __init__(self) -> None:
        self._revoked: set[str] = set()
        self._lock = threading.Lock()

    def revoke(self, jti: str) -> None:
        if jti:
            with self._lock:
                self._revoked.add(jti)

    def is_revoked(self, jti: str) -> bool:
        with self._lock:
            return jti in self._revoked

    def clear(self) -> None:
        with self._lock:
            self._revoked.clear()


revoked_tokens = TokenRevocationList()


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def has_permission(role: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role, set())
    return "*" in perms or permission in perms


def issue_passenger_token(passenger: dict[str, Any], config: Config) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": passenger["passenger_id"],
        "email": passenger["email"],
        "full_name": passenger["full_name"],
        "token_type": "passenger",
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int((now + dt.timedelta(hours=config.JWT_EXPIRY_HOURS)).timestamp()),
    }
    return jwt.encode(payload, config.PASSENGER_JWT_SECRET, algorithm="HS256")


def issue_admin_token(admin_user: dict[str, Any], config: Config) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": admin_user["admin_id"],
        "email": admin_user["email"],
        "full_name": admin_user["full_name"],
        "role": admin_user["role"],
        "token_type": "admin",
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int((now + dt.timedelta(hours=config.ADMIN_JWT_EXPIRY_HOURS)).timestamp()),
    }
    return jwt.encode(payload, config.ADMIN_JWT_SECRET, algorithm="HS256")


def _extract_bearer() -> str | None:
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    return None


def require_passenger_auth(config: Config):
    """Decorator requiring a valid passenger JWT."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = _extract_bearer()
            if not token:
                return jsonify({"error": "Authentication required"}), 401
            try:
                claims = jwt.decode(token, config.PASSENGER_JWT_SECRET, algorithms=["HS256"])
            except jwt.PyJWTError:
                return jsonify({"error": "Invalid or expired passenger token"}), 401
            if claims.get("token_type") != "passenger" or revoked_tokens.is_revoked(
                claims.get("jti", "")
            ):
                return jsonify({"error": "Invalid passenger session"}), 401
            g.passenger_claims = claims
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def require_admin_auth(config: Config, repo, permission: str | None = None):
    """Decorator enforcing strict separate admin JWT + active account + RBAC permission."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = _extract_bearer()
            if not token:
                return jsonify({"error": "Admin authentication required"}), 401
            try:
                claims = jwt.decode(token, config.ADMIN_JWT_SECRET, algorithms=["HS256"])
            except jwt.PyJWTError:
                return jsonify({"error": "Invalid or expired admin token"}), 401
            if claims.get("token_type") != "admin" or revoked_tokens.is_revoked(
                claims.get("jti", "")
            ):
                return jsonify({"error": "Admin session revoked or invalid"}), 401

            admin_user = repo.get("AdminUsers", {"admin_id": claims.get("sub")})
            if not admin_user or admin_user.get("account_status") != "active":
                return jsonify({"error": "Admin account inactive or not found"}), 403

            role = admin_user.get("role", "")
            if role not in ADMIN_ROLES:
                return jsonify({"error": "Invalid administrative role"}), 403
            if permission and not has_permission(role, permission):
                return (
                    jsonify(
                        {
                            "error": "Forbidden: insufficient role permissions",
                            "required_permission": permission,
                            "role": role,
                        }
                    ),
                    403,
                )

            g.admin_user = admin_user
            g.admin_claims = claims
            return fn(*args, **kwargs)

        return wrapper

    return decorator
