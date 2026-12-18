"""Tests for strict Passenger vs Admin separation, RBAC roles, and unauthorized access blocks."""
from __future__ import annotations

from tests.conftest import login_admin


def test_passenger_cannot_access_admin_endpoints(client):
    # Register a passenger and obtain passenger JWT
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Regular Passenger",
            "email": "pax@example.com",
            "password": "PassengerPass!123",
        },
    )
    assert reg.status_code == 201
    pax_token = reg.get_json()["token"]

    # Passenger token must be rejected on /api/admin/dashboard (different secret + token_type)
    r_dash = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {pax_token}"})
    assert r_dash.status_code == 401

    # Unauthenticated request must also fail
    r_unauth = client.post("/api/admin/buses", json={"bus_number": "HACK-01"})
    assert r_unauth.status_code == 401


def test_rbac_transport_admin_vs_gps_operator_vs_super_admin(client):
    transport_token = login_admin(client, "transport@citybus.test")
    gps_token = login_admin(client, "gps@citybus.test")
    super_token = login_admin(client, "super@citybus.test")

    # Transport Admin CAN create a bus, CANNOT register GPS devices
    r_bus = client.post(
        "/api/admin/buses",
        headers={"Authorization": f"Bearer {transport_token}"},
        json={"bus_number": "NYC-999", "route_id": "RT-NYC-M15"},
    )
    assert r_bus.status_code == 201

    r_dev_forbidden = client.post(
        "/api/admin/gps/devices",
        headers={"Authorization": f"Bearer {transport_token}"},
        json={"bus_id": "BUS-101"},
    )
    assert r_dev_forbidden.status_code == 403

    # GPS Operator CAN view GPS & register devices, CANNOT delete buses or send SNS announcements
    r_gps_ok = client.get("/api/admin/gps", headers={"Authorization": f"Bearer {gps_token}"})
    assert r_gps_ok.status_code == 200

    r_del_forbidden = client.delete(
        "/api/admin/buses/BUS-101",
        headers={"Authorization": f"Bearer {gps_token}"},
    )
    assert r_del_forbidden.status_code == 403

    # Super Admin CAN read audit logs and manage admin users
    r_audit = client.get("/api/admin/audit-logs", headers={"Authorization": f"Bearer {super_token}"})
    assert r_audit.status_code == 200
    assert len(r_audit.get_json()["logs"]) >= 1


def test_admin_logout_revokes_token(client):
    token = login_admin(client, "super@citybus.test")
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/admin/me", headers=headers).status_code == 200
    assert client.post("/api/admin/logout", headers=headers).status_code == 200
    assert client.get("/api/admin/me", headers=headers).status_code == 401
