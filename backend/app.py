"""Flask application factory and entrypoint for Global City Bus Tracking Platform."""
from __future__ import annotations

import os

from flask import Flask, send_from_directory
from flask_cors import CORS

from config import Config
from db.repository import DynamoRepository
from routes.admin_routes import create_admin_bp
from routes.auth_routes import create_auth_bp
from routes.health import create_health_bp
from routes.public_routes import create_public_bp
from routes.tracking_routes import create_tracking_bp
from services.demo_simulator import DemoGpsSimulator
from services.gps_service import GpsService
from services.notification_service import NotificationService


def create_app(
    config: Config | None = None,
    dynamodb_resource=None,
    sns_client=None,
) -> Flask:
    cfg = config or Config()
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False

    origins = "*" if cfg.CORS_ORIGINS == "*" else [o.strip() for o in cfg.CORS_ORIGINS.split(",")]
    CORS(app, resources={r"/api/*": {"origins": origins}})

    repo = DynamoRepository(cfg, dynamodb_resource=dynamodb_resource)
    gps_service = GpsService(repo, cfg)
    demo_simulator = DemoGpsSimulator(repo, cfg)
    notif_service = NotificationService(repo, cfg, sns_client=sns_client)

    app.extensions["repo"] = repo
    app.extensions["config"] = cfg
    app.extensions["gps_service"] = gps_service
    app.extensions["demo_simulator"] = demo_simulator
    app.extensions["notif_service"] = notif_service

    app.register_blueprint(create_health_bp(cfg))
    app.register_blueprint(create_auth_bp(repo, cfg))
    app.register_blueprint(create_public_bp(repo, cfg, notif_service))
    app.register_blueprint(create_tracking_bp(repo, cfg, gps_service, demo_simulator))
    app.register_blueprint(
        create_admin_bp(repo, cfg, gps_service, demo_simulator, notif_service)
    )

    project_root = os.path.dirname(os.path.dirname(__file__))
    dist_dir = os.path.join(project_root, "frontend", "dist")
    public_images_dir = os.path.join(project_root, "frontend", "public", "images")
    fallback_dir = os.path.join(os.path.dirname(__file__), "static_fallback")

    @app.get("/images/<path:filename>")
    def serve_bus_images(filename: str):
        return send_from_directory(public_images_dir, filename)

    @app.get("/")
    @app.get("/<path:path>")
    def serve_frontend(path: str = ""):
        if path.startswith("api/"):
            return {"error": "API endpoint not found"}, 404
        if os.path.isdir(dist_dir):
            candidate = os.path.join(dist_dir, path)
            if path and os.path.isfile(candidate):
                return send_from_directory(dist_dir, path)
            return send_from_directory(dist_dir, "index.html")
        return send_from_directory(fallback_dir, "index.html")

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG", "0") == "1")
