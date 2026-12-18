"""Tests for worldwide map filtering, Haversine distance, nearby bus detection, and ETA."""
from __future__ import annotations

from services.geo_service import estimate_eta_minutes, haversine_km


def test_haversine_distance_accuracy():
    # New York City Hall (40.7128, -74.0060) to Union Square (40.7359, -73.9911) ~ 2.86 km
    d = haversine_km(40.7128, -74.0060, 40.7359, -73.9911)
    assert 2.5 <= d <= 3.2


def test_worldwide_search_filters(client):
    r_london = client.get("/api/tracking/live?mode=demo&country=United%20Kingdom")
    assert r_london.status_code == 200
    buses = r_london.get_json()["buses"]
    assert len(buses) >= 1
    assert all(b["country"] == "United Kingdom" for b in buses)

    r_search = client.get("/api/tracking/live?mode=demo&search=BLR-AC500")
    assert r_search.status_code == 200
    assert r_search.get_json()["count"] == 1
    assert r_search.get_json()["buses"][0]["city"] == "Bengaluru"


def test_nearby_buses_radius_and_eta(client):
    # Query near Central London (Victoria/Piccadilly ~ 51.51, -0.13)
    r_10km = client.get("/api/tracking/nearby?lat=51.51&lon=-0.13&radius_km=10&mode=demo")
    assert r_10km.status_code == 200
    data = r_10km.get_json()
    assert data["count"] >= 1
    for b in data["buses"]:
        assert b["distance_km"] <= 10.0
        assert isinstance(b["estimated_arrival_minutes"], int)

    # Query middle of Pacific Ocean (0, -160) -> 0 nearby buses
    r_empty = client.get("/api/tracking/nearby?lat=0.0&lon=-160.0&radius_km=10&mode=demo")
    assert r_empty.status_code == 200
    assert r_empty.get_json()["count"] == 0


def test_eta_returns_none_for_inactive_bus():
    assert estimate_eta_minutes(3.0, 30.0, "Inactive", True) is None
    assert estimate_eta_minutes(3.0, 30.0, "Operating", True) == 6
