"""Protected Administrator APIs: Auth, RBAC, Bus/Route/Schedule CRUD, GPS Monitoring, and SNS."""
from __future__ import annotations

import uuid
from typing import Any

from flask import Blueprint, g, jsonify, request

from config import Config
from db.repository import DynamoRepository
from extensions import limit_requests
from services.audit_service import record_audit_log
from services.auth_service import (
    ADMIN_ROLES,
    ROLE_PERMISSIONS,
    hash_password,
    issue_admin_token,
    require_admin_auth,
    revoked_tokens,
    verify_password,
)
from services.demo_simulator import DemoGpsSimulator
from services.geo_service import utc_now_iso
from services.gps_service import GpsService, generate_device_api_key
from services.notification_service import NotificationService


def create_admin_bp(
    repo: DynamoRepository,
    config: Config,
    gps_service: GpsService,
    demo_simulator: DemoGpsSimulator,
    notif_service: NotificationService,
) -> Blueprint:
    bp = Blueprint("admin", __name__, url_prefix="/api/admin")

    # ---------- Admin Authentication ----------
    @bp.post("/login")
    @limit_requests("admin_login", lambda: config.ADMIN_LOGIN_RATE_LIMIT_PER_MIN)
    def admin_login():
        data = request.get_json(silent=True) or {}
        email = str(data.get("email") or "").strip().lower()
        password = str(data.get("password") or "")
        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        admin_user = repo.get_admin_by_email(email)
        if not admin_user or not verify_password(password, admin_user.get("password_hash", "")):
            return jsonify({"error": "Invalid administrator credentials"}), 401
        if admin_user.get("account_status") != "active":
            return jsonify({"error": "Administrator account is disabled"}), 403

        token = issue_admin_token(admin_user, config)
        safe_admin = {k: v for k, v in admin_user.items() if k != "password_hash"}
        safe_admin["permissions"] = sorted(ROLE_PERMISSIONS.get(admin_user["role"], set()))
        record_audit_log(repo, admin_user, "ADMIN_LOGIN", f"admin:{admin_user['admin_id']}")
        return jsonify({"token": token, "admin": safe_admin})

    @bp.post("/logout")
    @require_admin_auth(config, repo)
    def admin_logout():
        revoked_tokens.revoke(g.admin_claims.get("jti", ""))
        record_audit_log(repo, g.admin_user, "ADMIN_LOGOUT", f"admin:{g.admin_user['admin_id']}")
        return jsonify({"message": "Admin session terminated"})

    @bp.get("/me")
    @require_admin_auth(config, repo)
    def admin_me():
        safe_admin = {k: v for k, v in g.admin_user.items() if k != "password_hash"}
        safe_admin["permissions"] = sorted(ROLE_PERMISSIONS.get(g.admin_user["role"], set()))
        return jsonify({"admin": safe_admin})

    # ---------- Admin Users (Super Admin only) ----------
    @bp.get("/users")
    @require_admin_auth(config, repo, permission="*")
    def list_admin_users():
        users = repo.list_all("AdminUsers")
        sanitized = [{k: v for k, v in u.items() if k != "password_hash"} for u in users]
        return jsonify({"admins": sanitized})

    @bp.post("/users")
    @require_admin_auth(config, repo, permission="*")
    def create_admin_user():
        data = request.get_json(silent=True) or {}
        full_name = str(data.get("full_name") or "").strip()
        email = str(data.get("email") or "").strip().lower()
        password = str(data.get("password") or "")
        role = str(data.get("role") or "").strip()
        if not full_name or not email or len(password) < 10 or role not in ADMIN_ROLES:
            return (
                jsonify(
                    {
                        "error": f"full_name, email, password (>=10 chars), and valid role {ADMIN_ROLES} required"
                    }
                ),
                400,
            )
        if repo.get_admin_by_email(email):
            return jsonify({"error": "Admin email already exists"}), 409

        admin_obj = {
            "admin_id": f"adm-{uuid.uuid4().hex[:10]}",
            "full_name": full_name,
            "email": email,
            "password_hash": hash_password(password),
            "role": role,
            "account_status": "active",
            "created_at": utc_now_iso(),
        }
        repo.put("AdminUsers", admin_obj, ("admin_id",))
        record_audit_log(
            repo, g.admin_user, "CREATE_ADMIN_USER", f"admin:{admin_obj['admin_id']}", details=role
        )
        return jsonify({"admin": {k: v for k, v in admin_obj.items() if k != "password_hash"}}), 201

    # ---------- Dashboard Overview ----------
    @bp.get("/dashboard")
    @require_admin_auth(config, repo, permission="dashboard:read")
    def dashboard():
        buses = repo.list_all("Buses")
        routes = repo.list_all("Routes")
        passengers = repo.list_all("Passengers")

        active_buses = 0
        inactive_buses = 0
        operating_buses = 0
        delayed_buses = 0
        gps_connected = 0
        gps_outdated = 0
        recent_updates: list[dict[str, Any]] = []

        for bus in buses:
            status = bus.get("operating_status", "Operating")
            if status == "Inactive":
                inactive_buses += 1
            else:
                active_buses += 1
            if status == "Operating":
                operating_buses += 1
            elif status == "Delayed":
                delayed_buses += 1

            latest_real = gps_service.get_latest_by_mode(bus["bus_id"], mode="real")
            health = gps_service.classify_gps_health(latest_real)
            if health == "Connected":
                gps_connected += 1
            elif health in ("Outdated", "Missing") and status != "Inactive":
                gps_outdated += 1

            latest_any = gps_service.get_latest_by_mode(bus["bus_id"], mode="all")
            if latest_any:
                recent_updates.append(
                    {
                        "bus_id": bus["bus_id"],
                        "bus_number": bus.get("bus_number", ""),
                        "route_id": bus.get("route_id", ""),
                        "operating_status": status,
                        "GPS_status": gps_service.classify_gps_health(latest_any),
                        "location_source": latest_any.get("location_source"),
                        "latitude": latest_any.get("latitude"),
                        "longitude": latest_any.get("longitude"),
                        "timestamp": latest_any.get("timestamp"),
                    }
                )

        recent_updates.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return jsonify(
            {
                "metrics": {
                    "total_registered_buses": len(buses),
                    "active_buses": active_buses,
                    "inactive_buses": inactive_buses,
                    "total_routes": len(routes),
                    "buses_currently_operating": operating_buses,
                    "delayed_buses": delayed_buses,
                    "gps_connected_buses": gps_connected,
                    "outdated_gps_buses": gps_outdated,
                    "total_registered_passengers": len(passengers),
                },
                "recent_bus_updates": recent_updates[:15],
            }
        )

    # ---------- Bus Management ----------
    @bp.get("/buses")
    @require_admin_auth(config, repo, permission="buses:read")
    def admin_list_buses():
        buses = repo.list_all("Buses")
        return jsonify({"buses": buses, "total": len(buses)})

    @bp.post("/buses")
    @require_admin_auth(config, repo, permission="buses:write")
    def admin_create_bus():
        data = request.get_json(silent=True) or {}
        bus_number = str(data.get("bus_number") or "").strip()
        if not bus_number:
            return jsonify({"error": "bus_number is required"}), 400

        bus_id = str(data.get("bus_id") or f"BUS-{uuid.uuid4().hex[:6].upper()}")
        if repo.get("Buses", {"bus_id": bus_id}):
            return jsonify({"error": "bus_id already exists"}), 409

        now_iso = utc_now_iso()
        bus = {
            "bus_id": bus_id,
            "bus_number": bus_number,
            "bus_type": str(data.get("bus_type") or "City Public Bus"),
            "route_id": str(data.get("route_id") or ""),
            "city": str(data.get("city") or ""),
            "country": str(data.get("country") or ""),
            "capacity": int(data.get("capacity") or 50),
            "operating_status": str(data.get("operating_status") or "Operating"),
            "service_availability": str(data.get("service_availability") or "Available"),
            "departure_time": str(data.get("departure_time") or "06:00"),
            "arrival_time": str(data.get("arrival_time") or "22:00"),
            "demo_enabled": bool(data.get("demo_enabled", True)),
            "created_at": now_iso,
            "updated_at": now_iso,
        }
        repo.put("Buses", bus, ("bus_id",))
        record_audit_log(repo, g.admin_user, "CREATE_BUS", f"bus:{bus_id}", details=bus_number)
        return jsonify({"bus": bus}), 201

    @bp.put("/buses/<bus_id>")
    @require_admin_auth(config, repo, permission="buses:write")
    def admin_update_bus(bus_id: str):
        bus = repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            return jsonify({"error": "Bus not found"}), 404
        data = request.get_json(silent=True) or {}

        editable = (
            "bus_number",
            "bus_type",
            "route_id",
            "city",
            "country",
            "capacity",
            "operating_status",
            "service_availability",
            "departure_time",
            "arrival_time",
            "demo_enabled",
        )
        for field in editable:
            if field in data:
                bus[field] = data[field]
        bus["updated_at"] = utc_now_iso()
        repo.put("Buses", bus, ("bus_id",))
        record_audit_log(repo, g.admin_user, "UPDATE_BUS", f"bus:{bus_id}")
        return jsonify({"bus": bus})

    @bp.delete("/buses/<bus_id>")
    @require_admin_auth(config, repo, permission="buses:write")
    def admin_delete_bus(bus_id: str):
        bus = repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            return jsonify({"error": "Bus not found"}), 404

        mode = request.args.get("mode", "delete")
        if mode == "deactivate":
            bus["operating_status"] = "Inactive"
            bus["service_availability"] = "Unavailable"
            bus["updated_at"] = utc_now_iso()
            repo.put("Buses", bus, ("bus_id",))
            record_audit_log(repo, g.admin_user, "DEACTIVATE_BUS", f"bus:{bus_id}")
            return jsonify({"message": "Bus deactivated", "bus": bus})

        repo.delete("Buses", {"bus_id": bus_id})
        record_audit_log(repo, g.admin_user, "DELETE_BUS", f"bus:{bus_id}")
        return jsonify({"message": "Bus deleted", "bus_id": bus_id})

    # ---------- Schedule Management ----------
    @bp.get("/schedules")
    @require_admin_auth(config, repo, permission="schedules:read")
    def admin_list_schedules():
        return jsonify({"schedules": repo.list_all("BusSchedules")})

    @bp.put("/buses/<bus_id>/schedule")
    @require_admin_auth(config, repo, permission="schedules:write")
    def admin_upsert_bus_schedule(bus_id: str):
        bus = repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            return jsonify({"error": "Bus not found"}), 404
        data = request.get_json(silent=True) or {}

        departure_time = str(data.get("departure_time") or bus.get("departure_time") or "").strip()
        arrival_time = str(data.get("arrival_time") or bus.get("arrival_time") or "").strip()
        route_id = str(data.get("route_id") or bus.get("route_id") or "").strip()
        operating_days = data.get("operating_days") or ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        schedule_status = str(data.get("schedule_status") or "Active")

        if not departure_time or not arrival_time:
            return jsonify({"error": "departure_time and arrival_time are required"}), 400

        schedule_id = str(data.get("schedule_id") or f"SCH-{bus_id}")
        schedule = {
            "schedule_id": schedule_id,
            "bus_id": bus_id,
            "route_id": route_id,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "operating_days": operating_days,
            "schedule_status": schedule_status,
            "updated_at": utc_now_iso(),
        }
        repo.put("BusSchedules", schedule, ("schedule_id",))

        bus["departure_time"] = departure_time
        bus["arrival_time"] = arrival_time
        if route_id:
            bus["route_id"] = route_id
        bus["updated_at"] = utc_now_iso()
        repo.put("Buses", bus, ("bus_id",))

        record_audit_log(repo, g.admin_user, "UPDATE_SCHEDULE", f"schedule:{schedule_id}")
        return jsonify({"schedule": schedule, "bus": bus})

    # ---------- Route & Stop Management ----------
    @bp.get("/routes")
    @require_admin_auth(config, repo, permission="routes:read")
    def admin_list_routes():
        return jsonify({"routes": repo.list_all("Routes")})

    @bp.post("/routes")
    @require_admin_auth(config, repo, permission="routes:write")
    def admin_create_route():
        data = request.get_json(silent=True) or {}
        route_name = str(data.get("route_name") or "").strip()
        origin = str(data.get("origin") or "").strip()
        destination = str(data.get("destination") or "").strip()
        city = str(data.get("city") or "").strip()
        country = str(data.get("country") or "").strip()
        if not route_name or not origin or not destination:
            return jsonify({"error": "route_name, origin, and destination are required"}), 400

        route_id = str(data.get("route_id") or f"RT-{uuid.uuid4().hex[:6].upper()}")
        if repo.get("Routes", {"route_id": route_id}):
            return jsonify({"error": "route_id already exists"}), 409

        route = {
            "route_id": route_id,
            "route_name": route_name,
            "origin": origin,
            "destination": destination,
            "city": city,
            "country": country,
            "estimated_duration_min": int(data.get("estimated_duration_min") or 45),
            "service_availability": str(data.get("service_availability") or "Daily 05:30 - 23:30"),
            "stops": data.get("stops") or [],
            "created_at": utc_now_iso(),
            "updated_at": utc_now_iso(),
        }
        repo.put("Routes", route, ("route_id",))
        record_audit_log(repo, g.admin_user, "CREATE_ROUTE", f"route:{route_id}")
        return jsonify({"route": route}), 201

    @bp.put("/routes/<route_id>")
    @require_admin_auth(config, repo, permission="routes:write")
    def admin_update_route(route_id: str):
        route = repo.get("Routes", {"route_id": route_id})
        if not route:
            return jsonify({"error": "Route not found"}), 404
        data = request.get_json(silent=True) or {}

        for field in (
            "route_name",
            "origin",
            "destination",
            "city",
            "country",
            "estimated_duration_min",
            "service_availability",
            "stops",
        ):
            if field in data:
                route[field] = data[field]

        route["updated_at"] = utc_now_iso()
        repo.put("Routes", route, ("route_id",))
        record_audit_log(repo, g.admin_user, "UPDATE_ROUTE", f"route:{route_id}")
        return jsonify({"route": route})

    # ---------- GPS Monitoring & Device Management ----------
    @bp.get("/gps")
    @require_admin_auth(config, repo, permission="gps:read")
    def admin_gps_overview():
        buses = repo.list_all("Buses")
        devices = repo.list_all("BusDevices")
        device_by_bus = {d["bus_id"]: d for d in devices if d.get("bus_id")}
        routes_map = {r["route_id"]: r for r in repo.list_all("Routes")}

        fleet = []
        for bus in buses:
            bus_id = bus["bus_id"]
            latest_real = gps_service.get_latest_by_mode(bus_id, mode="real")
            latest_any = gps_service.get_latest_by_mode(bus_id, mode="all")
            display_loc = latest_real or latest_any
            health = gps_service.classify_gps_health(latest_real)
            route = routes_map.get(bus.get("route_id", ""))
            dev = device_by_bus.get(bus_id)

            fleet.append(
                {
                    "bus_id": bus_id,
                    "bus_number": bus.get("bus_number", ""),
                    "bus_type": bus.get("bus_type", ""),
                    "route_id": bus.get("route_id", ""),
                    "route_name": route.get("route_name", "") if route else "",
                    "city": route.get("city", bus.get("city", "")) if route else bus.get("city", ""),
                    "country": route.get("country", bus.get("country", "")) if route else bus.get("country", ""),
                    "operating_status": bus.get("operating_status", "Operating"),
                    "demo_enabled": bus.get("demo_enabled", True),
                    "gps_health": health,
                    "device_id": dev.get("device_id") if dev else None,
                    "device_status": dev.get("device_status") if dev else "Unassigned",
                    "latest_location": display_loc,
                    "history": repo.get_bus_location_history(bus_id, limit=15),
                }
            )
        return jsonify({"fleet": fleet, "total": len(fleet)})

    @bp.post("/gps/manual")
    @require_admin_auth(config, repo, permission="gps:write")
    def admin_manual_gps_override():
        """Explicit ADMIN_MANUAL position marker — strictly separated from REAL_GPS."""
        data = request.get_json(silent=True) or {}
        bus_id = str(data.get("bus_id") or "").strip()
        bus = repo.get("Buses", {"bus_id": bus_id})
        if not bus:
            return jsonify({"error": "Bus not found"}), 404
        try:
            record = gps_service.record_admin_manual_location(
                bus=bus,
                latitude=data.get("latitude"),
                longitude=data.get("longitude"),
                admin_id=g.admin_user["admin_id"],
                note=str(data.get("note") or "Admin manual position update"),
            )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        record_audit_log(
            repo,
            g.admin_user,
            "ADMIN_MANUAL_GPS_UPDATE",
            f"bus:{bus_id}",
            details=f"{record['latitude']},{record['longitude']}",
        )
        return jsonify({"location": record}), 201

    @bp.post("/gps/demo/tick")
    @require_admin_auth(config, repo, permission="gps:write")
    def admin_demo_tick():
        updates = demo_simulator.step_once()
        return jsonify({"updated_count": len(updates), "updates": updates})

    @bp.get("/gps/devices")
    @require_admin_auth(config, repo, permission="gps:read")
    def admin_list_devices():
        devices = repo.list_all("BusDevices")
        sanitized = [{k: v for k, v in d.items() if k != "device_secret_hash"} for d in devices]
        return jsonify({"devices": sanitized, "total": len(sanitized)})

    @bp.post("/gps/devices")
    @require_admin_auth(config, repo, permission="devices:write")
    def admin_register_device():
        data = request.get_json(silent=True) or {}
        bus_id = str(data.get("bus_id") or "").strip()
        device_type = str(data.get("device_type") or "OBD-II Cellular GPS Tracker").strip()
        device_id = str(data.get("device_id") or f"DEV-{uuid.uuid4().hex[:8].upper()}")

        if not bus_id or not repo.get("Buses", {"bus_id": bus_id}):
            return jsonify({"error": "Valid assigned bus_id is required"}), 400
        if repo.get("BusDevices", {"device_id": device_id}):
            return jsonify({"error": "device_id already exists"}), 409

        raw_key, key_hash = generate_device_api_key()
        device = {
            "device_id": device_id,
            "bus_id": bus_id,
            "device_type": device_type,
            "device_secret_hash": key_hash,
            "authentication_status": "authorized",
            "last_connected": None,
            "device_status": "active",
            "created_at": utc_now_iso(),
        }
        repo.put("BusDevices", device, ("device_id",))
        record_audit_log(repo, g.admin_user, "REGISTER_GPS_DEVICE", f"device:{device_id}", details=bus_id)
        safe_dev = {k: v for k, v in device.items() if k != "device_secret_hash"}
        # One-time plaintext key returned exclusively at provisioning time
        return jsonify({"device": safe_dev, "device_key": raw_key}), 201

    @bp.put("/gps/devices/<device_id>")
    @require_admin_auth(config, repo, permission="devices:write")
    def admin_update_device(device_id: str):
        device = repo.get("BusDevices", {"device_id": device_id})
        if not device:
            return jsonify({"error": "GPS device not found"}), 404
        data = request.get_json(silent=True) or {}
        for field in ("bus_id", "device_type", "authentication_status", "device_status"):
            if field in data:
                device[field] = data[field]
        repo.put("BusDevices", device, ("device_id",))
        record_audit_log(repo, g.admin_user, "UPDATE_GPS_DEVICE", f"device:{device_id}")
        return jsonify({"device": {k: v for k, v in device.items() if k != "device_secret_hash"}})

    # ---------- Notifications (Amazon SNS) ----------
    @bp.get("/notifications")
    @require_admin_auth(config, repo, permission="notifications:read")
    def admin_list_notifications():
        items = repo.list_all("Notifications")
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return jsonify({"notifications": items})

    @bp.post("/notifications")
    @require_admin_auth(config, repo, permission="notifications:write")
    def admin_send_notification():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title") or "").strip()
        message = str(data.get("message") or "").strip()
        notif_type = str(data.get("notification_type") or "").strip()
        route_id = (str(data.get("route_id")).strip() if data.get("route_id") else None)
        bus_id = (str(data.get("bus_id")).strip() if data.get("bus_id") else None)
        if not title or not message or not notif_type:
            return jsonify({"error": "title, message, and notification_type are required"}), 400
        try:
            record = notif_service.send_admin_notification(
                title=title,
                message=message,
                notification_type=notif_type,
                route_id=route_id,
                bus_id=bus_id,
                sent_by_admin_id=g.admin_user["admin_id"],
            )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        record_audit_log(
            repo,
            g.admin_user,
            "SEND_SNS_NOTIFICATION",
            f"notification:{record['notification_id']}",
            details=notif_type,
        )
        return jsonify({"notification": record}), 201

    # ---------- Audit Logs ----------
    @bp.get("/audit-logs")
    @require_admin_auth(config, repo, permission="*")
    def admin_audit_logs():
        logs = repo.list_all("AdminAuditLogs")
        logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return jsonify({"logs": logs[:100]})

    return bp
