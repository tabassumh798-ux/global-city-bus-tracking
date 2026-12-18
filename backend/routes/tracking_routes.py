"""Real-time global GPS ingestion, live tracking, nearby bus detection, and bus telemetry APIs."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from config import Config
from db.repository import DynamoRepository
from extensions import limit_requests
from services.demo_simulator import DemoGpsSimulator
from services.geo_service import estimate_eta_minutes, haversine_km, validate_coordinates
from services.gps_service import GpsService, GpsValidationError, SOURCE_DEMO_DATA


def create_tracking_bp(
    repo: DynamoRepository,
    config: Config,
    gps_service: GpsService,
    demo_simulator: DemoGpsSimulator,
) -> Blueprint:
    bp = Blueprint("tracking", __name__, url_prefix="/api/tracking")

    @bp.post("/location")
    @limit_requests("gps_ingest", lambda: config.GPS_RATE_LIMIT_PER_MIN)
    def ingest_location():
        """Accept authenticated GPS telemetry from authorized bus devices or feeds."""
        payload = request.get_json(silent=True) or {}
        header_device_id = request.headers.get("X-Device-Id")
        header_device_key = request.headers.get("X-Device-Key")
        try:
            record = gps_service.ingest_real_gps(
                payload,
                header_device_id=header_device_id,
                header_device_key=header_device_key,
            )
            return jsonify({"status": "accepted", "location": record}), 201
        except GpsValidationError as exc:
            return jsonify({"error": str(exc)}), exc.status_code

    def _enrich_live_bus(bus: dict, route: dict | None, latest_loc: dict | None) -> dict:
        gps_health = gps_service.classify_gps_health(latest_loc)
        return {
            "bus_id": bus["bus_id"],
            "bus_number": bus.get("bus_number", ""),
            "bus_type": bus.get("bus_type", "City Public Bus"),
            "route_id": bus.get("route_id", ""),
            "route_name": route.get("route_name", "") if route else "",
            "origin": route.get("origin", "") if route else "",
            "destination": route.get("destination", "") if route else "",
            "city": route.get("city", bus.get("city", "")) if route else bus.get("city", ""),
            "country": route.get("country", bus.get("country", "")) if route else bus.get("country", ""),
            "operating_status": bus.get("operating_status", "Operating"),
            "service_availability": bus.get("service_availability", "Available"),
            "departure_time": bus.get("departure_time", ""),
            "arrival_time": bus.get("arrival_time", ""),
            "latitude": latest_loc.get("latitude") if latest_loc else None,
            "longitude": latest_loc.get("longitude") if latest_loc else None,
            "speed": latest_loc.get("speed") if latest_loc else None,
            "direction": latest_loc.get("direction") if latest_loc else None,
            "gps_timestamp": latest_loc.get("timestamp") if latest_loc else None,
            "location_source": latest_loc.get("location_source") if latest_loc else "NONE",
            "GPS_status": gps_health,
            "is_demo": bool(latest_loc and latest_loc.get("location_source") == SOURCE_DEMO_DATA),
        }

    @bp.get("/live")
    def get_live_buses():
        mode = (request.args.get("mode") or "real").strip().lower()
        if mode not in ("real", "demo", "all"):
            return jsonify({"error": "mode must be 'real', 'demo', or 'all'"}), 400

        tick = request.args.get("tick", "0") == "1"
        if mode == "demo" and tick:
            demo_simulator.step_once()

        search = (request.args.get("search") or "").strip().lower()
        country = (request.args.get("country") or "").strip().lower()
        city = (request.args.get("city") or "").strip().lower()
        route_filter = (request.args.get("route_id") or "").strip().lower()
        bus_num_filter = (request.args.get("bus_number") or "").strip().lower()

        buses = repo.list_all("Buses")
        routes_map = {r["route_id"]: r for r in repo.list_all("Routes")}

        results = []
        for bus in buses:
            if bus.get("operating_status") == "Inactive":
                continue
            route = routes_map.get(bus.get("route_id", ""))
            latest = gps_service.get_latest_by_mode(bus["bus_id"], mode=mode)
            if not latest:
                continue

            enriched = _enrich_live_bus(bus, route, latest)
            if country and enriched["country"].lower() != country:
                continue
            if city and enriched["city"].lower() != city:
                continue
            if route_filter and enriched["route_id"].lower() != route_filter:
                continue
            if bus_num_filter and bus_num_filter not in enriched["bus_number"].lower():
                continue
            if search:
                haystack = " ".join(
                    [
                        enriched["bus_id"],
                        enriched["bus_number"],
                        enriched["route_id"],
                        enriched["route_name"],
                        enriched["city"],
                        enriched["country"],
                        enriched["origin"],
                        enriched["destination"],
                    ]
                ).lower()
                if search not in haystack:
                    continue
            results.append(enriched)

        return jsonify(
            {
                "mode": mode,
                "is_demo_mode": mode == "demo",
                "count": len(results),
                "buses": results,
            }
        )

    @bp.get("/nearby")
    def get_nearby_buses():
        raw_lat = request.args.get("lat")
        raw_lon = request.args.get("lon")
        try:
            user_lat, user_lon = validate_coordinates(raw_lat, raw_lon)
        except ValueError as exc:
            return jsonify({"error": f"Valid lat and lon query params are required: {exc}"}), 400

        try:
            radius_km = float(request.args.get("radius_km", "5"))
        except ValueError:
            return jsonify({"error": "radius_km must be numeric"}), 400
        if not (0.1 <= radius_km <= 500.0):
            return jsonify({"error": "radius_km must be between 0.1 and 500 km"}), 400

        mode = (request.args.get("mode") or "real").strip().lower()
        if mode not in ("real", "demo", "all"):
            return jsonify({"error": "mode must be 'real', 'demo', or 'all'"}), 400

        if mode == "demo" and request.args.get("tick", "0") == "1":
            demo_simulator.step_once()

        buses = repo.list_all("Buses")
        routes_map = {r["route_id"]: r for r in repo.list_all("Routes")}

        nearby = []
        for bus in buses:
            if bus.get("operating_status") == "Inactive":
                continue
            latest = gps_service.get_latest_by_mode(bus["bus_id"], mode=mode)
            if not latest:
                continue
            dist_km = haversine_km(user_lat, user_lon, latest["latitude"], latest["longitude"])
            if dist_km <= radius_km:
                route = routes_map.get(bus.get("route_id", ""))
                item = _enrich_live_bus(bus, route, latest)
                item["distance_km"] = dist_km
                item["estimated_arrival_minutes"] = estimate_eta_minutes(
                    dist_km,
                    latest.get("speed"),
                    bus.get("operating_status", "Operating"),
                    has_route_data=bool(route),
                )
                nearby.append(item)

        nearby.sort(key=lambda b: b["distance_km"])
        return jsonify(
            {
                "passenger_location": {"latitude": user_lat, "longitude": user_lon},
                "radius_km": radius_km,
                "mode": mode,
                "count": len(nearby),
                "buses": nearby,
            }
        )

    @bp.get("/bus/<bus_id>")
    def get_bus_tracking_detail(bus_id: str):
        bus = repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            return jsonify({"error": "Bus not found"}), 404

        mode = (request.args.get("mode") or "all").strip().lower()
        if mode not in ("real", "demo", "all"):
            mode = "all"

        route = repo.get("Routes", {"route_id": bus.get("route_id", "")}) if bus.get("route_id") else None
        schedules = repo.get_schedules_by_bus(bus_id)
        latest = gps_service.get_latest_by_mode(bus_id, mode=mode)
        history = repo.get_bus_location_history(bus_id, limit=25)
        if mode == "real":
            history = [h for h in history if h.get("location_source") != SOURCE_DEMO_DATA]
        elif mode == "demo":
            history = [h for h in history if h.get("location_source") == SOURCE_DEMO_DATA]

        detail = _enrich_live_bus(bus, route, latest)
        return jsonify(
            {
                "bus": detail,
                "route": route,
                "schedules": schedules,
                "history": history,
            }
        )

    return bp
