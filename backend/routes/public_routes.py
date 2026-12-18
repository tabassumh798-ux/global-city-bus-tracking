"""Public & Passenger routes: routes, buses, schedules, public alerts, and SNS subscriptions."""
from __future__ import annotations

from flask import Blueprint, g, jsonify, request

from config import Config
from db.repository import DynamoRepository
from services.auth_service import require_passenger_auth
from services.notification_service import NotificationService


def create_public_bp(
    repo: DynamoRepository, config: Config, notif_service: NotificationService
) -> Blueprint:
    bp = Blueprint("public", __name__, url_prefix="/api")

    @bp.get("/routes")
    def list_routes():
        q = (request.args.get("search") or "").strip().lower()
        country = (request.args.get("country") or "").strip().lower()
        city = (request.args.get("city") or "").strip().lower()

        routes = repo.list_all("Routes")
        filtered = []
        for r in routes:
            if country and r.get("country", "").lower() != country:
                continue
            if city and r.get("city", "").lower() != city:
                continue
            if q:
                haystack = " ".join(
                    [
                        r.get("route_id", ""),
                        r.get("route_name", ""),
                        r.get("origin", ""),
                        r.get("destination", ""),
                        r.get("city", ""),
                        r.get("country", ""),
                    ]
                ).lower()
                if q not in haystack:
                    continue
            filtered.append(r)
        filtered.sort(key=lambda x: (x.get("country", ""), x.get("city", ""), x.get("route_id", "")))
        return jsonify({"routes": filtered, "total": len(filtered)})

    @bp.get("/routes/<route_id>")
    def get_route(route_id: str):
        route = repo.get("Routes", {"route_id": route_id})
        if not route:
            return jsonify({"error": "Route not found"}), 404
        buses = repo.get_buses_by_route(route_id)
        schedules = repo.get_schedules_by_route(route_id)
        return jsonify({"route": route, "buses": buses, "schedules": schedules})

    @bp.get("/buses")
    def list_buses():
        route_id = (request.args.get("route_id") or "").strip()
        bus_type = (request.args.get("bus_type") or "").strip().lower()
        buses = repo.get_buses_by_route(route_id) if route_id else repo.list_all("Buses")
        if bus_type:
            buses = [b for b in buses if b.get("bus_type", "").lower() == bus_type]
        return jsonify({"buses": buses, "total": len(buses)})

    @bp.get("/schedules")
    def list_schedules():
        route_id = (request.args.get("route_id") or "").strip()
        bus_id = (request.args.get("bus_id") or "").strip()
        if bus_id:
            schedules = repo.get_schedules_by_bus(bus_id)
        elif route_id:
            schedules = repo.get_schedules_by_route(route_id)
        else:
            schedules = repo.list_all("BusSchedules")
        return jsonify({"schedules": schedules, "total": len(schedules)})

    @bp.get("/alerts/public")
    def public_alerts():
        alerts = repo.list_all("Notifications")
        alerts.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return jsonify({"alerts": alerts[:25]})

    @bp.get("/alerts/subscriptions")
    @require_passenger_auth(config)
    def my_subscriptions():
        subs = repo.get_subscriptions_by_passenger(g.passenger_claims["sub"])
        return jsonify({"subscriptions": subs})

    @bp.post("/alerts/subscribe")
    @require_passenger_auth(config)
    def subscribe_alert():
        data = request.get_json(silent=True) or {}
        route_id = str(data.get("route_id") or "").strip()
        email = str(data.get("email") or g.passenger_claims.get("email") or "").strip()
        if not route_id or not email:
            return jsonify({"error": "route_id and email are required"}), 400
        route = repo.get("Routes", {"route_id": route_id})
        if not route:
            return jsonify({"error": "Route not found"}), 404
        sub = notif_service.subscribe_passenger_email(
            g.passenger_claims["sub"], email, route_id
        )
        return jsonify({"subscription": sub}), 201

    @bp.delete("/alerts/subscriptions/<subscription_id>")
    @require_passenger_auth(config)
    def delete_subscription(subscription_id: str):
        sub = repo.get("AlertSubscriptions", {"subscription_id": subscription_id})
        if not sub or sub.get("passenger_id") != g.passenger_claims["sub"]:
            return jsonify({"error": "Subscription not found"}), 404
        repo.delete("AlertSubscriptions", {"subscription_id": subscription_id})
        return jsonify({"message": "Unsubscribed successfully"})

    return bp
