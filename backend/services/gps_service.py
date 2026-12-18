"""GPS device authentication, telemetry validation, ingestion, and status classification."""
from __future__ import annotations

import datetime as dt
import math
import secrets
from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from db.repository import DynamoRepository
from services.geo_service import parse_utc_iso, utc_now, utc_now_iso, validate_coordinates

SOURCE_REAL_GPS = "REAL_GPS"
SOURCE_DEMO_DATA = "DEMO_DATA"
SOURCE_ADMIN_MANUAL = "ADMIN_MANUAL"


def generate_device_api_key() -> tuple[str, str]:
    """Generate a plaintext device key (returned once at registration) and its salted hash."""
    raw_key = f"cb_dev_{secrets.token_urlsafe(24)}"
    return raw_key, generate_password_hash(raw_key, method="pbkdf2:sha256", salt_length=16)


def verify_device_key(raw_key: str, stored_hash: str) -> bool:
    if not raw_key or not stored_hash:
        return False
    return check_password_hash(stored_hash, raw_key)


class GpsValidationError(ValueError):
    """Raised when incoming GPS telemetry fails validation or device auth."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


class GpsService:
    """Handles authenticated GPS ingestion, status evaluation, and strict REAL/DEMO isolation."""

    def __init__(self, repo: DynamoRepository, config: Config) -> None:
        self.repo = repo
        self.config = config

    def ingest_real_gps(
        self,
        payload: dict[str, Any],
        header_device_id: str | None = None,
        header_device_key: str | None = None,
    ) -> dict[str, Any]:
        """Authenticate GPS hardware/feed and store a REAL_GPS BusLocations record."""
        device_id = (header_device_id or payload.get("device_id") or "").strip()
        device_key = (header_device_key or payload.get("device_key") or "").strip()
        if not device_id or not device_key:
            raise GpsValidationError("Missing GPS device credentials (device_id / device_key)", 401)

        device = self.repo.get("BusDevices", {"device_id": device_id})
        if not device:
            raise GpsValidationError("Unauthorized GPS device", 401)
        if device.get("authentication_status") != "authorized" or device.get("device_status") != "active":
            raise GpsValidationError("GPS device is revoked or inactive", 403)
        if not verify_device_key(device_key, device.get("device_secret_hash", "")):
            raise GpsValidationError("Invalid GPS device credentials", 401)

        bus_id = str(payload.get("bus_id") or "").strip()
        if not bus_id:
            raise GpsValidationError("bus_id is required", 400)
        if device.get("bus_id") != bus_id:
            raise GpsValidationError("GPS device is not assigned to the specified bus_id", 403)

        bus = self.repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            raise GpsValidationError("Bus not found", 404)

        try:
            lat, lon = validate_coordinates(payload.get("latitude"), payload.get("longitude"))
        except ValueError as exc:
            raise GpsValidationError(str(exc), 400) from exc

        speed = float(payload.get("speed", 0.0))
        direction = float(payload.get("direction", 0.0))
        if not math.isfinite(speed) or not (0.0 <= speed <= 180.0):
            raise GpsValidationError("speed must be between 0 and 180 km/h", 400)
        if not math.isfinite(direction) or not (0.0 <= direction <= 360.0):
            raise GpsValidationError("direction must be between 0 and 360 degrees", 400)

        raw_ts = payload.get("gps_timestamp") or payload.get("timestamp")
        if not raw_ts:
            raise GpsValidationError("gps_timestamp (UTC ISO-8601) is required", 400)
        try:
            gps_dt = parse_utc_iso(str(raw_ts))
        except ValueError as exc:
            raise GpsValidationError(f"Invalid gps_timestamp: {exc}", 400) from exc

        now = utc_now()
        age_seconds = (now - gps_dt).total_seconds()
        if age_seconds > self.config.GPS_MAX_AGE_SECONDS:
            raise GpsValidationError(
                f"Stale GPS record rejected (age {int(age_seconds)}s > {self.config.GPS_MAX_AGE_SECONDS}s)",
                422,
            )
        if age_seconds < -self.config.GPS_MAX_FUTURE_SKEW_SECONDS:
            raise GpsValidationError("Future GPS timestamp exceeds allowed clock skew", 422)

        utc_ts = gps_dt.isoformat().replace("+00:00", "Z")
        ttl_epoch = int((now + dt.timedelta(days=self.config.GPS_HISTORY_RETENTION_DAYS)).timestamp())
        route_id = str(payload.get("route_id") or bus.get("route_id") or "")
        bus_status = str(payload.get("bus_status") or bus.get("operating_status") or "Operating")

        record = {
            "bus_id": bus_id,
            "bus_number": bus.get("bus_number", ""),
            "timestamp": utc_ts,
            "latitude": lat,
            "longitude": lon,
            "speed": round(speed, 2),
            "direction": round(direction, 1),
            "route_id": route_id,
            "bus_status": bus_status,
            "location_source": SOURCE_REAL_GPS,
            "GPS_status": "Connected",
            "device_id": device_id,
            "is_demo": False,
            "ttl_epoch": ttl_epoch,
        }
        self.repo.put("BusLocations", record, ("bus_id", "timestamp"))

        device["last_connected"] = utc_now_iso()
        self.repo.put("BusDevices", device, ("device_id",))

        bus["last_gps_timestamp"] = utc_ts
        bus["last_location_source"] = SOURCE_REAL_GPS
        bus["operating_status"] = bus_status
        bus["updated_at"] = utc_now_iso()
        self.repo.put("Buses", bus, ("bus_id",))

        return record

    def record_admin_manual_location(
        self,
        bus: dict[str, Any],
        latitude: float,
        longitude: float,
        admin_id: str,
        note: str = "",
    ) -> dict[str, Any]:
        """Explicitly tagged ADMIN_MANUAL override — never labelled as REAL_GPS."""
        lat, lon = validate_coordinates(latitude, longitude)
        now = utc_now()
        utc_ts = now.isoformat().replace("+00:00", "Z")
        ttl_epoch = int((now + dt.timedelta(days=self.config.GPS_HISTORY_RETENTION_DAYS)).timestamp())
        record = {
            "bus_id": bus["bus_id"],
            "bus_number": bus.get("bus_number", ""),
            "timestamp": utc_ts,
            "latitude": lat,
            "longitude": lon,
            "speed": 0.0,
            "direction": 0.0,
            "route_id": bus.get("route_id", ""),
            "bus_status": bus.get("operating_status", "Operating"),
            "location_source": SOURCE_ADMIN_MANUAL,
            "GPS_status": "Admin Manual",
            "updated_by_admin": admin_id,
            "note": note,
            "is_demo": False,
            "ttl_epoch": ttl_epoch,
        }
        self.repo.put("BusLocations", record, ("bus_id", "timestamp"))
        bus["last_gps_timestamp"] = utc_ts
        bus["last_location_source"] = SOURCE_ADMIN_MANUAL
        bus["updated_at"] = utc_ts
        self.repo.put("Buses", bus, ("bus_id",))
        return record

    def classify_gps_health(self, latest: dict[str, Any] | None) -> str:
        """Return GPS connection health for monitoring dashboards."""
        if not latest:
            return "Missing"
        src = latest.get("location_source", "")
        if src == SOURCE_DEMO_DATA:
            return "Simulated (DEMO)"
        if src == SOURCE_ADMIN_MANUAL:
            return "Admin Manual"
        try:
            ts = parse_utc_iso(latest["timestamp"])
        except (KeyError, ValueError):
            return "Outdated"
        age = (utc_now() - ts).total_seconds()
        if age <= self.config.GPS_OUTDATED_THRESHOLD_SECONDS:
            return "Connected"
        return "Outdated"

    def get_latest_by_mode(
        self, bus_id: str, mode: str = "real"
    ) -> dict[str, Any] | None:
        """Return latest BusLocations record matching the requested tracking mode."""
        history = self.repo.get_bus_location_history(bus_id, limit=25)
        if mode == "demo":
            for rec in history:
                if rec.get("location_source") == SOURCE_DEMO_DATA:
                    return rec
            return None
        if mode == "all":
            return history[0] if history else None
        # Default 'real': strictly exclude DEMO_DATA so simulated positions never masquerade as real
        for rec in history:
            if rec.get("location_source") in (SOURCE_REAL_GPS, SOURCE_ADMIN_MANUAL):
                return rec
        return None
