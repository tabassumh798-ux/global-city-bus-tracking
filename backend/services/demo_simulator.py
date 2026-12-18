"""DEMO GPS simulator generating clearly labelled simulated bus movements along routes."""
from __future__ import annotations

import datetime as dt
import threading
import time
from typing import Any

from config import Config
from db.repository import DynamoRepository
from services.geo_service import bearing_degrees, haversine_km, utc_now
from services.gps_service import SOURCE_DEMO_DATA


class DemoGpsSimulator:
    """Advances simulated bus positions along their assigned route waypoints."""

    def __init__(self, repo: DynamoRepository, config: Config) -> None:
        self.repo = repo
        self.config = config
        self._lock = threading.Lock()
        self._progress: dict[str, float] = {}
        self._last_tick = time.monotonic()

    def step_once(self) -> list[dict[str, Any]]:
        """Advance all demo-enabled active buses by elapsed time and persist DEMO_DATA points."""
        with self._lock:
            now_mono = time.monotonic()
            dt_sec = max(1.0, min(15.0, now_mono - self._last_tick))
            self._last_tick = now_mono

            buses = self.repo.list_all("Buses")
            routes = {r["route_id"]: r for r in self.repo.list_all("Routes")}
            now = utc_now()
            utc_ts = now.isoformat().replace("+00:00", "Z")
            ttl_epoch = int((now + dt.timedelta(days=2)).timestamp())
            updates: list[dict[str, Any]] = []

            for idx, bus in enumerate(buses):
                if bus.get("operating_status") == "Inactive" or not bus.get("demo_enabled", True):
                    continue
                route = routes.get(bus.get("route_id", ""))
                if not route:
                    continue
                stops = route.get("stops", [])
                if len(stops) < 2:
                    continue

                bus_id = bus["bus_id"]
                if bus_id not in self._progress:
                    # Spread buses evenly along the route initially
                    self._progress[bus_id] = (idx * 0.23) % 1.0

                speed_kmh = 34.0 if bus.get("operating_status") != "Delayed" else 19.0
                # Total route polyline distance
                segments: list[tuple[dict[str, Any], dict[str, Any], float]] = []
                total_km = 0.0
                for s_i in range(len(stops) - 1):
                    d = max(
                        0.1,
                        haversine_km(
                            stops[s_i]["lat"],
                            stops[s_i]["lon"],
                            stops[s_i + 1]["lat"],
                            stops[s_i + 1]["lon"],
                        ),
                    )
                    segments.append((stops[s_i], stops[s_i + 1], d))
                    total_km += d

                km_step = (speed_kmh / 3600.0) * dt_sec * 4.0
                progress = (self._progress[bus_id] + (km_step / max(total_km, 0.5))) % 1.0
                self._progress[bus_id] = progress

                target_km = progress * total_km
                accum = 0.0
                lat, lon, brng = stops[0]["lat"], stops[0]["lon"], 0.0
                for start_s, end_s, seg_km in segments:
                    if accum + seg_km >= target_km:
                        frac = (target_km - accum) / seg_km
                        lat = round(start_s["lat"] + (end_s["lat"] - start_s["lat"]) * frac, 6)
                        lon = round(start_s["lon"] + (end_s["lon"] - start_s["lon"]) * frac, 6)
                        brng = bearing_degrees(start_s["lat"], start_s["lon"], end_s["lat"], end_s["lon"])
                        break
                    accum += seg_km

                record = {
                    "bus_id": bus_id,
                    "bus_number": bus.get("bus_number", ""),
                    "timestamp": utc_ts,
                    "latitude": lat,
                    "longitude": lon,
                    "speed": speed_kmh,
                    "direction": brng,
                    "route_id": route["route_id"],
                    "bus_status": bus.get("operating_status", "Operating"),
                    "location_source": SOURCE_DEMO_DATA,
                    "GPS_status": "Simulated (DEMO)",
                    "is_demo": True,
                    "ttl_epoch": ttl_epoch,
                }
                self.repo.put("BusLocations", record, ("bus_id", "timestamp"))
                updates.append(record)

            return updates
