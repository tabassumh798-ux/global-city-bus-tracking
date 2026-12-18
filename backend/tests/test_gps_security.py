"""Tests for GPS device authentication, coordinate/timestamp validation, and REAL vs DEMO isolation."""
from __future__ import annotations

import datetime as dt

from services.geo_service import utc_now_iso
from tests.conftest import login_admin


def _provision_device(client, bus_id: str = "BUS-101") -> tuple[str, str]:
    token = login_admin(client, "gps@citybus.test")
    resp = client.post(
        "/api/admin/gps/devices",
        headers={"Authorization": f"Bearer {token}"},
        json={"bus_id": bus_id, "device_type": "Teltonika FMB920"},
    )
    assert resp.status_code == 201
    data = resp.get_json()
    return data["device"]["device_id"], data["device_key"]


def test_real_gps_ingestion_requires_valid_device_auth(client):
    device_id, device_key = _provision_device(client, "BUS-101")

    # Reject missing credentials
    r_missing = client.post(
        "/api/tracking/location",
        json={
            "bus_id": "BUS-101",
            "latitude": 40.7128,
            "longitude": -74.006,
            "speed": 32,
            "direction": 90,
            "gps_timestamp": utc_now_iso(),
        },
    )
    assert r_missing.status_code == 401

    # Reject wrong device key
    r_bad = client.post(
        "/api/tracking/location",
        headers={"X-Device-Id": device_id, "X-Device-Key": "wrong-key"},
        json={
            "bus_id": "BUS-101",
            "latitude": 40.7128,
            "longitude": -74.006,
            "gps_timestamp": utc_now_iso(),
        },
    )
    assert r_bad.status_code == 401

    # Reject device submitting for a different bus
    r_mismatch = client.post(
        "/api/tracking/location",
        headers={"X-Device-Id": device_id, "X-Device-Key": device_key},
        json={
            "bus_id": "BUS-201",
            "latitude": 51.5074,
            "longitude": -0.1278,
            "gps_timestamp": utc_now_iso(),
        },
    )
    assert r_mismatch.status_code == 403

    # Accept valid authorized device submission
    r_ok = client.post(
        "/api/tracking/location",
        headers={"X-Device-Id": device_id, "X-Device-Key": device_key},
        json={
            "bus_id": "BUS-101",
            "latitude": 40.7359,
            "longitude": -73.9911,
            "speed": 41.5,
            "direction": 15.0,
            "gps_timestamp": utc_now_iso(),
        },
    )
    assert r_ok.status_code == 201
    loc = r_ok.get_json()["location"]
    assert loc["location_source"] == "REAL_GPS"
    assert loc["is_demo"] is False
    assert loc["GPS_status"] == "Connected"


def test_gps_validation_rejects_bad_coords_and_stale_timestamps(client):
    device_id, device_key = _provision_device(client, "BUS-101")
    headers = {"X-Device-Id": device_id, "X-Device-Key": device_key}

    # Invalid latitude > 90
    r_lat = client.post(
        "/api/tracking/location",
        headers=headers,
        json={
            "bus_id": "BUS-101",
            "latitude": 95.5,
            "longitude": -74.0,
            "gps_timestamp": utc_now_iso(),
        },
    )
    assert r_lat.status_code == 400

    # Stale timestamp (> 5 minutes old)
    stale_ts = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=20)).isoformat().replace(
        "+00:00", "Z"
    )
    r_stale = client.post(
        "/api/tracking/location",
        headers=headers,
        json={
            "bus_id": "BUS-101",
            "latitude": 40.73,
            "longitude": -73.99,
            "gps_timestamp": stale_ts,
        },
    )
    assert r_stale.status_code == 422


def test_demo_data_never_leaks_into_real_gps_mode(client):
    # In real mode before any REAL_GPS device sends data, BUS-101 must NOT show DEMO_DATA
    r_real = client.get("/api/tracking/live?mode=real")
    assert r_real.status_code == 200
    assert r_real.get_json()["count"] == 0

    # In demo mode, seeded DEMO_DATA appears and is explicitly labelled is_demo=True
    r_demo = client.get("/api/tracking/live?mode=demo&tick=1")
    assert r_demo.status_code == 200
    demo_buses = r_demo.get_json()["buses"]
    assert len(demo_buses) > 0
    assert all(b["is_demo"] is True and b["location_source"] == "DEMO_DATA" for b in demo_buses)
