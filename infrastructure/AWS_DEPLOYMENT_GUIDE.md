# AWS Cloud Deployment & Hardware GPS Integration Guide

## 1. Provision DynamoDB Tables & Amazon SNS Topic

Deploy the included CloudFormation stack:

```bash
aws cloudformation deploy \
  --template-file infrastructure/cloudformation-template.yaml \
  --stack-name global-city-bus-platform \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides TablePrefix=CityBus_ AlertEmailEndpoint=ops@yourdomain.com
```

Or create tables programmatically via Boto3:

```bash
STORAGE_BACKEND=dynamodb python backend/scripts/create_tables.py
```

## 2. Configure Production Environment Secrets

Never hardcode secrets or admin passwords in source code. Supply them via AWS Secrets Manager / SSM Parameter Store or environment variables:

```env
FLASK_ENV=production
STORAGE_BACKEND=dynamodb
AWS_REGION=us-east-1
DYNAMODB_TABLE_PREFIX=CityBus_
PASSENGER_JWT_SECRET=<32+ byte random secret>
ADMIN_JWT_SECRET=<separate 32+ byte random secret>
SNS_TOPIC_ARN=arn:aws:sns:us-east-1:<account-id>:CityBusTransitAlerts
SNS_USE_MOCK=false
```

## 3. Bootstrap the Initial Super Admin

```bash
BOOTSTRAP_ADMIN_EMAIL=superadmin@yourdomain.com \
BOOTSTRAP_ADMIN_PASSWORD='<StrongPassword123!>' \
python backend/scripts/seed_admin.py
```

## 4. Connect Authorized Real-World GPS Hardware or Official Feeds

1. Log in at `/admin/login` as a `Super Admin` or `GPS Operator`.
2. Open **GPS Devices** (`/admin/devices`) and register a device assigned to a `bus_id`.
3. Copy the one-time `device_id` and `device_key`.
4. Configure your GPS device gateway or GTFS-RT bridge to send HTTPS POST requests:

```bash
curl -X POST https://api.yourdomain.com/api/tracking/location \
  -H "Content-Type: application/json" \
  -H "X-Device-Id: DEV-XXXXXXXX" \
  -H "X-Device-Key: cb_dev_..." \
  -d '{
    "bus_id": "BUS-101",
    "latitude": 40.7527,
    "longitude": -73.9772,
    "speed": 36.4,
    "direction": 22.0,
    "gps_timestamp": "2026-12-17T06:00:00Z",
    "bus_status": "Operating"
  }'
```

- Records submitted through `/api/tracking/location` are validated for coordinate bounds, timestamp freshness (`GPS_MAX_AGE_SECONDS=300`), and device-to-bus binding, and stored as `location_source="REAL_GPS"`.
- Simulated movement routes remain isolated under `location_source="DEMO_DATA"`.
