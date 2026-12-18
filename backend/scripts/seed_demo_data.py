"""Seed worldwide transit routes, multi-type buses, schedules, and initial DEMO_DATA positions."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import Config
from db.repository import DynamoRepository
from services.demo_simulator import DemoGpsSimulator
from services.geo_service import utc_now_iso

GLOBAL_ROUTES = [
    {
        "route_id": "RT-NYC-M15",
        "route_name": "Manhattan Select M15 Express",
        "origin": "South Ferry Terminal",
        "destination": "East Harlem 125th St",
        "city": "New York",
        "country": "United States",
        "estimated_duration_min": 52,
        "service_availability": "24/7 Metro Express",
        "stops": [
            {"stop_id": "NYC-1", "name": "South Ferry", "lat": 40.7019, "lon": -74.0132},
            {"stop_id": "NYC-2", "name": "City Hall / Fulton", "lat": 40.7128, "lon": -74.0060},
            {"stop_id": "NYC-3", "name": "Union Square 14th", "lat": 40.7359, "lon": -73.9911},
            {"stop_id": "NYC-4", "name": "Midtown 42nd St", "lat": 40.7527, "lon": -73.9772},
            {"stop_id": "NYC-5", "name": "Upper East 86th", "lat": 40.7794, "lon": -73.9558},
            {"stop_id": "NYC-6", "name": "East Harlem 125th", "lat": 40.8043, "lon": -73.9375},
        ],
    },
    {
        "route_id": "RT-LON-38",
        "route_name": "Central London Heritage 38",
        "origin": "Victoria Station",
        "destination": "Hackney Central",
        "city": "London",
        "country": "United Kingdom",
        "estimated_duration_min": 48,
        "service_availability": "Daily 05:00 - 00:30",
        "stops": [
            {"stop_id": "LON-1", "name": "Victoria Station", "lat": 51.4952, "lon": -0.1439},
            {"stop_id": "LON-2", "name": "Piccadilly Circus", "lat": 51.5101, "lon": -0.1342},
            {"stop_id": "LON-3", "name": "Bloomsbury / Holborn", "lat": 51.5174, "lon": -0.1200},
            {"stop_id": "LON-4", "name": "Angel Islington", "lat": 51.5322, "lon": -0.1058},
            {"stop_id": "LON-5", "name": "Hackney Central", "lat": 51.5469, "lon": -0.0554},
        ],
    },
    {
        "route_id": "RT-BLR-500D",
        "route_name": "Bengaluru Outer Ring Volvo 500D",
        "origin": "Silk Board Junction",
        "destination": "Hebbal Flyover",
        "city": "Bengaluru",
        "country": "India",
        "estimated_duration_min": 65,
        "service_availability": "Daily 05:30 - 23:00",
        "stops": [
            {"stop_id": "BLR-1", "name": "Silk Board", "lat": 12.9177, "lon": 77.6238},
            {"stop_id": "BLR-2", "name": "Bellandur Gate", "lat": 12.9279, "lon": 77.6762},
            {"stop_id": "BLR-3", "name": "Marathahalli Bridge", "lat": 12.9569, "lon": 77.7011},
            {"stop_id": "BLR-4", "name": "KR Puram", "lat": 13.0012, "lon": 77.6800},
            {"stop_id": "BLR-5", "name": "Hebbal", "lat": 13.0358, "lon": 77.5970},
        ],
    },
    {
        "route_id": "RT-TYO-01",
        "route_name": "Tokyo Yamanote Smart Link",
        "origin": "Shibuya Station",
        "destination": "Tokyo Station Marunouchi",
        "city": "Tokyo",
        "country": "Japan",
        "estimated_duration_min": 38,
        "service_availability": "Daily 05:15 - 23:45",
        "stops": [
            {"stop_id": "TYO-1", "name": "Shibuya", "lat": 35.6580, "lon": 139.7016},
            {"stop_id": "TYO-2", "name": "Roppongi Hills", "lat": 35.6604, "lon": 139.7292},
            {"stop_id": "TYO-3", "name": "Shimbashi", "lat": 35.6664, "lon": 139.7583},
            {"stop_id": "TYO-4", "name": "Tokyo Station", "lat": 35.6812, "lon": 139.7671},
        ],
    },
    {
        "route_id": "RT-BER-100",
        "route_name": "Berlin Mitte Panorama 100",
        "origin": "Zoologischer Garten",
        "destination": "Alexanderplatz",
        "city": "Berlin",
        "country": "Germany",
        "estimated_duration_min": 34,
        "service_availability": "Daily 05:30 - 00:00",
        "stops": [
            {"stop_id": "BER-1", "name": "Zoo Berlin", "lat": 52.5069, "lon": 13.3326},
            {"stop_id": "BER-2", "name": "Siegessäule", "lat": 52.5145, "lon": 13.3501},
            {"stop_id": "BER-3", "name": "Brandenburg Gate", "lat": 52.5163, "lon": 13.3777},
            {"stop_id": "BER-4", "name": "Alexanderplatz", "lat": 52.5219, "lon": 13.4132},
        ],
    },
    {
        "route_id": "RT-DXB-E101",
        "route_name": "Dubai Marina Intercity E101",
        "origin": "Ibn Battuta Metro",
        "destination": "Downtown Burj Vista",
        "city": "Dubai",
        "country": "United Arab Emirates",
        "estimated_duration_min": 40,
        "service_availability": "Daily 05:00 - 01:00",
        "stops": [
            {"stop_id": "DXB-1", "name": "Ibn Battuta", "lat": 25.0405, "lon": 55.1173},
            {"stop_id": "DXB-2", "name": "Dubai Marina", "lat": 25.0805, "lon": 55.1403},
            {"stop_id": "DXB-3", "name": "Mall of Emirates", "lat": 25.1181, "lon": 55.2006},
            {"stop_id": "DXB-4", "name": "Downtown Dubai", "lat": 25.1972, "lon": 55.2744},
        ],
    },
    {
        "route_id": "RT-SGP-36",
        "route_name": "Singapore Changi Airport Shuttle 36",
        "origin": "Changi Terminal 3",
        "destination": "Marina Bay Sands",
        "city": "Singapore",
        "country": "Singapore",
        "estimated_duration_min": 44,
        "service_availability": "Daily 06:00 - 23:55",
        "stops": [
            {"stop_id": "SGP-1", "name": "Changi T3", "lat": 1.3562, "lon": 103.9869},
            {"stop_id": "SGP-2", "name": "Marine Parade", "lat": 1.3025, "lon": 103.9056},
            {"stop_id": "SGP-3", "name": "Suntec City", "lat": 1.2953, "lon": 103.8588},
            {"stop_id": "SGP-4", "name": "Marina Bay", "lat": 1.2834, "lon": 103.8607},
        ],
    },
    {
        "route_id": "RT-TOR-504",
        "route_name": "Toronto King Transit Corridor",
        "origin": "Dundas West",
        "destination": "Distillery Loop",
        "city": "Toronto",
        "country": "Canada",
        "estimated_duration_min": 36,
        "service_availability": "24/7 Blue Night",
        "stops": [
            {"stop_id": "TOR-1", "name": "Dundas West", "lat": 43.6566, "lon": -79.4526},
            {"stop_id": "TOR-2", "name": "Spadina & King", "lat": 43.6454, "lon": -79.3949},
            {"stop_id": "TOR-3", "name": "Union / Yonge", "lat": 43.6491, "lon": -79.3779},
            {"stop_id": "TOR-4", "name": "Distillery Loop", "lat": 43.6503, "lon": -79.3596},
        ],
    },
]

GLOBAL_BUSES = [
    ("BUS-101", "M15-EV01", "Modern Electric Bus", "RT-NYC-M15", "New York", "United States", 65, "Operating", "05:30", "23:30"),
    ("BUS-102", "M15-ART2", "Articulated City Bus", "RT-NYC-M15", "New York", "United States", 110, "Operating", "06:00", "22:00"),
    ("BUS-201", "LDN-DD38", "Double-Decker Bus", "RT-LON-38", "London", "United Kingdom", 86, "Operating", "05:15", "00:15"),
    ("BUS-202", "LDN-EV39", "Electric Bus", "RT-LON-38", "London", "United Kingdom", 60, "Delayed", "06:00", "23:00"),
    ("BUS-301", "BLR-AC500", "AC City Bus", "RT-BLR-500D", "Bengaluru", "India", 52, "Operating", "05:30", "22:30"),
    ("BUS-302", "BLR-NAC51", "Non-AC Public Bus", "RT-BLR-500D", "Bengaluru", "India", 58, "Operating", "06:15", "21:45"),
    ("BUS-401", "TYO-CP01", "City Public Transport Bus", "RT-TYO-01", "Tokyo", "Japan", 56, "Operating", "05:20", "23:40"),
    ("BUS-501", "BER-SC100", "School Bus", "RT-BER-100", "Berlin", "Germany", 44, "Operating", "07:00", "17:30"),
    ("BUS-601", "DXB-LUX01", "Luxury Coach", "RT-DXB-E101", "Dubai", "United Arab Emirates", 48, "Operating", "05:30", "00:30"),
    ("BUS-701", "SGP-IC36", "Intercity Bus", "RT-SGP-36", "Singapore", "Singapore", 54, "Operating", "06:00", "23:55"),
    ("BUS-801", "TOR-504E", "Electric Bus", "RT-TOR-504", "Toronto", "Canada", 62, "Operating", "05:00", "23:59"),
]


def seed_all(repo: DynamoRepository | None = None) -> dict[str, int]:
    cfg = Config()
    repo = repo or DynamoRepository(cfg)
    now_iso = utc_now_iso()

    for route in GLOBAL_ROUTES:
        existing = repo.get("Routes", {"route_id": route["route_id"]})
        if not existing:
            item = dict(route)
            item["created_at"] = now_iso
            item["updated_at"] = now_iso
            repo.put("Routes", item, ("route_id",))

    for (
        bus_id,
        bus_number,
        bus_type,
        route_id,
        city,
        country,
        capacity,
        status,
        dep,
        arr,
    ) in GLOBAL_BUSES:
        if not repo.get("Buses", {"bus_id": bus_id}):
            repo.put(
                "Buses",
                {
                    "bus_id": bus_id,
                    "bus_number": bus_number,
                    "bus_type": bus_type,
                    "route_id": route_id,
                    "city": city,
                    "country": country,
                    "capacity": capacity,
                    "operating_status": status,
                    "service_availability": "Available",
                    "departure_time": dep,
                    "arrival_time": arr,
                    "demo_enabled": True,
                    "created_at": now_iso,
                    "updated_at": now_iso,
                },
                ("bus_id",),
            )
            repo.put(
                "BusSchedules",
                {
                    "schedule_id": f"SCH-{bus_id}",
                    "bus_id": bus_id,
                    "route_id": route_id,
                    "departure_time": dep,
                    "arrival_time": arr,
                    "operating_days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                    "schedule_status": "Active",
                    "updated_at": now_iso,
                },
                ("schedule_id",),
            )

    sim = DemoGpsSimulator(repo, cfg)
    updates = sim.step_once()
    return {"routes": len(GLOBAL_ROUTES), "buses": len(GLOBAL_BUSES), "demo_positions": len(updates)}


if __name__ == "__main__":
    summary = seed_all()
    print(f"Seeded global transit dataset: {summary}")
