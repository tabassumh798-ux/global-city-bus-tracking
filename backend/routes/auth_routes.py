"""Passenger authentication endpoints (completely isolated from Admin auth)."""
from __future__ import annotations

import uuid

from flask import Blueprint, g, jsonify, request

from config import Config
from db.repository import DynamoRepository
from services.auth_service import (
    hash_password,
    issue_passenger_token,
    require_passenger_auth,
    revoked_tokens,
    verify_password,
)
from services.geo_service import utc_now_iso


def create_auth_bp(repo: DynamoRepository, config: Config) -> Blueprint:
    bp = Blueprint("passenger_auth", __name__, url_prefix="/api/auth")

    @bp.post("/register")
    def register():
        data = request.get_json(silent=True) or {}
        full_name = str(data.get("full_name") or "").strip()
        email = str(data.get("email") or "").strip().lower()
        password = str(data.get("password") or "")
        phone = str(data.get("phone") or "").strip()
        city = str(data.get("city") or "").strip()

        if not full_name or not email or len(password) < 8:
            return (
                jsonify(
                    {"error": "full_name, valid email, and password (min 8 chars) are required"}
                ),
                400,
            )
        if repo.get_passenger_by_email(email):
            return jsonify({"error": "An account with this email already exists"}), 409

        passenger = {
            "passenger_id": f"pax-{uuid.uuid4().hex[:10]}",
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "city": city,
            "password_hash": hash_password(password),
            "account_status": "active",
            "created_at": utc_now_iso(),
        }
        repo.put("Passengers", passenger, ("passenger_id",))
        token = issue_passenger_token(passenger, config)
        safe_user = {k: v for k, v in passenger.items() if k != "password_hash"}
        return jsonify({"token": token, "user": safe_user}), 201

    @bp.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email") or "").strip().lower()
        password = str(data.get("password") or "")
        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        passenger = repo.get_passenger_by_email(email)
        if not passenger or not verify_password(password, passenger.get("password_hash", "")):
            return jsonify({"error": "Invalid email or password"}), 401
        if passenger.get("account_status", "active") != "active":
            return jsonify({"error": "Passenger account is inactive"}), 403

        token = issue_passenger_token(passenger, config)
        safe_user = {k: v for k, v in passenger.items() if k != "password_hash"}
        return jsonify({"token": token, "user": safe_user})

    @bp.post("/logout")
    @require_passenger_auth(config)
    def logout():
        revoked_tokens.revoke(g.passenger_claims.get("jti", ""))
        return jsonify({"message": "Logged out successfully"})

    @bp.get("/me")
    @require_passenger_auth(config)
    def me():
        passenger = repo.get("Passengers", {"passenger_id": g.passenger_claims["sub"]})
        if not passenger:
            return jsonify({"error": "Passenger not found"}), 404
        safe_user = {k: v for k, v in passenger.items() if k != "password_hash"}
        return jsonify({"user": safe_user})

    return bp
