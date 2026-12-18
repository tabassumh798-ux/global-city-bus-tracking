"""Tests for Admin Bus/Route/Schedule CRUD, manual GPS labelling, and SNS notifications."""
from __future__ import annotations

from tests.conftest import login_admin


def test_admin_bus_route_schedule_lifecycle_and_manual_gps_label(client):
    token = login_admin(client, "super@citybus.test")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create route
    r_rt = client.post(
        "/api/admin/routes",
        headers=headers,
        json={
            "route_id": "RT-PAR-72",
            "route_name": "Paris Seine Express 72",
            "origin": "Gare de Lyon",
            "destination": "Parc de Saint-Cloud",
            "city": "Paris",
            "country": "France",
            "estimated_duration_min": 42,
            "stops": [
                {"stop_id": "PAR-1", "name": "Gare de Lyon", "lat": 48.8443, "lon": 2.3744},
                {"stop_id": "PAR-2", "name": "Chatelet", "lat": 48.8584, "lon": 2.3470},
            ],
        },
    )
    assert r_rt.status_code == 201

    # 2. Add a stop to route
    r_rt_upd = client.put(
        "/api/admin/routes/RT-PAR-72",
        headers=headers,
        json={
            "stops": [
                {"stop_id": "PAR-1", "name": "Gare de Lyon", "lat": 48.8443, "lon": 2.3744},
                {"stop_id": "PAR-2", "name": "Chatelet", "lat": 48.8584, "lon": 2.3470},
                {"stop_id": "PAR-3", "name": "Tour Eiffel", "lat": 48.8584, "lon": 2.2945},
            ]
        },
    )
    assert r_rt_upd.status_code == 200
    assert len(r_rt_upd.get_json()["route"]["stops"]) == 3

    # 3. Create bus & update schedule
    r_bus = client.post(
        "/api/admin/buses",
        headers=headers,
        json={
            "bus_id": "BUS-PAR-01",
            "bus_number": "PAR-EV72",
            "bus_type": "Electric Bus",
            "route_id": "RT-PAR-72",
            "city": "Paris",
            "country": "France",
        },
    )
    assert r_bus.status_code == 201

    r_sch = client.put(
        "/api/admin/buses/BUS-PAR-01/schedule",
        headers=headers,
        json={
            "departure_time": "06:30",
            "arrival_time": "22:45",
            "operating_days": ["Mon", "Tue", "Wed", "Thu", "Fri"],
        },
    )
    assert r_sch.status_code == 200
    assert r_sch.get_json()["bus"]["departure_time"] == "06:30"

    # 4. Admin manual location must be explicitly tagged ADMIN_MANUAL (never REAL_GPS)
    r_manual = client.post(
        "/api/admin/gps/manual",
        headers=headers,
        json={"bus_id": "BUS-PAR-01", "latitude": 48.8566, "longitude": 2.3522},
    )
    assert r_manual.status_code == 201
    loc = r_manual.get_json()["location"]
    assert loc["location_source"] == "ADMIN_MANUAL"
    assert loc["GPS_status"] == "Admin Manual"

    # 5. Send notification
    r_notif = client.post(
        "/api/admin/notifications",
        headers=headers,
        json={
            "title": "Delay on Route 72",
            "message": "10 min traffic delay near Chatelet.",
            "notification_type": "Bus Delay",
            "route_id": "RT-PAR-72",
            "bus_id": "BUS-PAR-01",
        },
    )
    assert r_notif.status_code == 201
    assert "Delivered" in r_notif.get_json()["notification"]["delivery_status"]

    # 6. Deactivate and delete bus
    r_deact = client.delete("/api/admin/buses/BUS-PAR-01?mode=deactivate", headers=headers)
    assert r_deact.status_code == 200
    assert r_deact.get_json()["bus"]["operating_status"] == "Inactive"
