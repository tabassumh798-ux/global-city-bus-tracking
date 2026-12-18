"""Geospatial distance, coordinate validation, bearing, ETA, and UTC time helpers."""
from __future__ import annotations

import datetime as dt
import math
from typing import Any

EARTH_RADIUS_KM = 6371.0088


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def utc_now_iso() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")


def parse_utc_iso(value: str) -> dt.datetime:
    """Parse an ISO-8601 UTC timestamp string into an aware UTC datetime."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Timestamp must be a non-empty ISO-8601 string")
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def validate_coordinates(lat: Any, lon: Any) -> tuple[float, float]:
    """Validate latitude [-90, 90] and longitude [-180, 180], rejecting booleans/NaN/Inf."""
    if isinstance(lat, bool) or isinstance(lon, bool):
        raise ValueError("Coordinates must be numeric, not boolean")
    try:
        lat_f = float(lat)
        lon_f = float(lon)
    except (TypeError, ValueError) as exc:
        raise ValueError("Latitude and longitude must be valid numbers") from exc
    if not (math.isfinite(lat_f) and math.isfinite(lon_f)):
        raise ValueError("Coordinates must be finite numbers")
    if not (-90.0 <= lat_f <= 90.0):
        raise ValueError("Latitude must be between -90 and 90")
    if not (-180.0 <= lon_f <= 180.0):
        raise ValueError("Longitude must be between -180 and 180")
    return round(lat_f, 6), round(lon_f, 6)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two WGS84 points."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(EARTH_RADIUS_KM * c, 3)


def bearing_degrees(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute forward azimuth bearing (0-360 degrees) from point 1 to point 2."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_lon = math.radians(lon2 - lon1)
    y = math.sin(d_lon) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(d_lon)
    brng = math.degrees(math.atan2(y, x))
    return round((brng + 360.0) % 360.0, 1)


def estimate_eta_minutes(
    distance_km: float,
    speed_kmh: float | None,
    bus_status: str,
    has_route_data: bool = True,
) -> int | None:
    """Estimate bus arrival time in minutes when GPS and route context are sufficient."""
    if bus_status in ("Inactive", "Out of Service", "Maintenance"):
        return None
    if not has_route_data or distance_km < 0:
        return None
    effective_speed = float(speed_kmh) if speed_kmh and float(speed_kmh) >= 8.0 else 28.0
    if bus_status == "Delayed":
        effective_speed = max(12.0, effective_speed * 0.72)
    minutes = (distance_km / effective_speed) * 60.0
    return max(1, int(round(minutes)))
