# GLOBAL CITY BUS ROUTE TRACKING & SMART TRANSPORT MANAGEMENT SYSTEM

A full-stack cloud-ready transportation platform built with **React + Vite + Leaflet.js (OpenStreetMap)**, **Python Flask**, **Boto3 / Amazon DynamoDB**, and **Amazon SNS**.

## Key Features

- **Redesigned CITY BUS Homepage**: Hero fleet showcase, 10 bus type cards with visual assets, how GPS tracking works, live map preview, popular routes, nearby bus preview, and responsive #142B4A / #2697E8 design system.
- **Global Real-Time GPS Tracking (`/track`)**: Interactive worldwide OpenStreetMap with Leaflet.js, country/city/bus/route search, browser Geolocation `USE MY CURRENT LOCATION`, distance readout, UTC/local timestamp display, and strict separation between **REAL GPS MODE** (`REAL_GPS`) and **DEMO GPS MODE** (`DEMO_DATA`).
- **Nearby Bus Locator (`/nearby`)**: Permission-first browser geolocation, 1 / 3 / 5 / 10 km radius filters, Haversine distance sorting, ETA calculation, and route inspection.
- **Separate Role-Based Admin Portal (`/admin/login`, `/admin/dashboard`)**:
  - Separate `AdminUsers` table & isolated JWT secret.
  - RBAC roles: `Super Admin`, `Transport Admin`, `GPS Operator`.
  - Full Bus, Route/Stop, Schedule, GPS Device Provisioning, GPS Monitoring (with explicit `ADMIN_MANUAL` tagging), Amazon SNS Notification Center, and `AdminAuditLogs`.
- **GPS Ingestion Security (`POST /api/tracking/location`)**: Device ID + PBKDF2-hashed key authentication, bus-to-device binding, coordinate bounds validation, stale/future timestamp rejection, and per-IP/device sliding-window rate limiting.

## Project Structure

```
global-city-bus-tracking/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── extensions.py
│   ├── requirements.txt
│   ├── db/
│   │   ├── dynamo_client.py
│   │   ├── repository.py
│   │   └── schemas.py
│   ├── routes/
│   │   ├── admin_routes.py
│   │   ├── auth_routes.py
│   │   ├── health.py
│   │   ├── public_routes.py
│   │   └── tracking_routes.py
│   ├── services/
│   │   ├── audit_service.py
│   │   ├── auth_service.py
│   │   ├── demo_simulator.py
│   │   ├── geo_service.py
│   │   ├── gps_service.py
│   │   └── notification_service.py
│   ├── scripts/
│   │   ├── create_tables.py
│   │   ├── seed_admin.py
│   │   └── seed_demo_data.py
│   └── tests/
│       ├── conftest.py
│       ├── test_admin_crud_sns.py
│       ├── test_admin_rbac.py
│       ├── test_dynamodb_layer.py
│       ├── test_gps_security.py
│       └── test_tracking_geo.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── public/images/buses/
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       ├── api/client.js
│       ├── context/
│       │   ├── AdminAuthContext.jsx
│       │   └── AuthContext.jsx
│       ├── components/
│       │   ├── BusMap.jsx
│       │   ├── Footer.jsx
│       │   ├── Navbar.jsx
│       │   ├── ProtectedAdminRoute.jsx
│       │   └── StatusBadge.jsx
│       └── pages/
│           ├── AdminBusesPage.jsx
│           ├── AdminDashboardPage.jsx
│           ├── AdminGpsDevicesPage.jsx
│           ├── AdminGpsMonitorPage.jsx
│           ├── AdminLayout.jsx
│           ├── AdminLoginPage.jsx
│           ├── AdminNotificationsPage.jsx
│           ├── AdminRoutesPage.jsx
│           ├── AdminSchedulesPage.jsx
│           ├── GlobalTrackingPage.jsx
│           ├── HomePage.jsx
│           ├── NearbyBusesPage.jsx
│           ├── PassengerAuthPage.jsx
│           └── RoutesPage.jsx
└── infrastructure/
    ├── AWS_DEPLOYMENT_GUIDE.md
    ├── cloudformation-template.yaml
    └── nginx.conf
```

## Quick Start (Local Development)

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/seed_demo_data.py
BOOTSTRAP_ADMIN_EMAIL=admin@citybus.local BOOTSTRAP_ADMIN_PASSWORD=ChangeMeNow!123 python scripts/seed_admin.py
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Run Backend Tests
```bash
cd backend
pytest tests -v
```
