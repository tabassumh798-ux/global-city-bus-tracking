"""Generate PDF documentation and ZIP project bundle deliverables."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[2]
PDF_PATH = ROOT / "Global_City_Bus_Tracking_Documentation.pdf"
ZIP_PATH = ROOT / "global-city-bus-tracking.zip"


def build_pdf() -> Path:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_fill_color(20, 43, 74)
    pdf.rect(0, 0, 210, 36, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_xy(12, 10)
    pdf.cell(0, 9, "GLOBAL CITY BUS ROUTE TRACKING & SMART TRANSPORT PLATFORM", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_x(12)
    pdf.cell(0, 7, "System Architecture, API Reference, Security & AWS Deployment Guide", ln=True)

    pdf.set_text_color(20, 43, 74)
    pdf.ln(14)

    sections = [
        (
            "1. Platform Overview",
            "CITY BUS integrates a React 18 + Leaflet.js (OpenStreetMap) frontend, a Python Flask REST API "
            "backend, Boto3 Amazon DynamoDB storage, and Amazon SNS email alerting.\n"
            "Local Web URL (when Flask backend is running): http://127.0.0.1:5000\n"
            "Project Directory: C:\\Users\\shaik\\.gemini\\antigravity\\scratch\\global-city-bus-tracking",
        ),
        (
            "2. Core & Upgraded Features",
            "- Global Real-Time GPS Tracking (/track): Worldwide OpenStreetMap, bus/city/country/route search, "
            "browser Geolocation (USE MY CURRENT LOCATION), UTC/local timestamps, and strict REAL_GPS vs DEMO_DATA isolation.\n"
            "- Nearby Bus Locator (/nearby): Permission-first GPS, 1/3/5/10 km filters, Haversine distance, and ETA.\n"
            "- Separate Admin Portal (/admin/login, /admin/dashboard): Isolated AdminUsers JWT secret, RBAC roles "
            "(Super Admin, Transport Admin, GPS Operator), Bus/Route/Schedule/Device CRUD, GPS Monitoring, and SNS alerts.",
        ),
        (
            "3. DynamoDB Tables & GSIs",
            "Passengers (email-index), AdminUsers (email-index), Routes (country-city-index), Buses (route-index, "
            "bus-number-index), BusDevices (bus-index), BusLocations (source-index, 30-day TTL), BusSchedules "
            "(bus-index, route-index), AlertSubscriptions (passenger-index, route-index), Notifications, and "
            "AdminAuditLogs (admin-index, 90-day TTL).",
        ),
        (
            "4. Key REST API Endpoints",
            "Tracking: POST /api/tracking/location (device-auth), GET /api/tracking/live, GET /api/tracking/nearby, "
            "GET /api/tracking/bus/<bus_id>\n"
            "Passenger: POST /api/auth/register, POST /api/auth/login, GET /api/routes, POST /api/alerts/subscribe\n"
            "Admin: POST /api/admin/login, POST /api/admin/logout, GET /api/admin/dashboard, CRUD /api/admin/buses, "
            "CRUD /api/admin/routes, PUT /api/admin/buses/<id>/schedule, GET /api/admin/gps, POST /api/admin/gps/devices, "
            "POST /api/admin/notifications",
        ),
        (
            "5. GPS Security & AWS Deployment",
            "- GPS devices authenticate with X-Device-Id and PBKDF2-hashed X-Device-Key bound to bus_id.\n"
            "- Coordinates (-90..90, -180..180) and UTC freshness (<=300s) are enforced server-side.\n"
            "- Manual admin overrides are tagged ADMIN_MANUAL; simulated routes are tagged DEMO_DATA.\n"
            "- Deploy AWS resources via infrastructure/cloudformation-template.yaml and bootstrap the initial admin "
            "with backend/scripts/seed_admin.py.",
        ),
    ]

    for title, body in sections:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(38, 151, 232)
        pdf.cell(0, 8, title, ln=True)
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.5, body)
        pdf.ln(3)

    pdf.output(str(PDF_PATH))
    return PDF_PATH


def build_zip() -> Path:
    exclude_dirs = {".venv", "node_modules", ".pytest_cache", "__pycache__", "dist"}
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in ROOT.rglob("*"):
            if path == ZIP_PATH:
                continue
            if any(part in exclude_dirs for part in path.parts):
                continue
            if path.is_file():
                zf.write(path, path.relative_to(ROOT))
    return ZIP_PATH


if __name__ == "__main__":
    p = build_pdf()
    z = build_zip()
    print(f"Created PDF: {p} ({p.stat().st_size} bytes)")
    print(f"Created ZIP: {z} ({z.stat().st_size} bytes)")
