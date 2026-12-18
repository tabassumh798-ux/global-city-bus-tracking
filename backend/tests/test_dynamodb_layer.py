"""Integration tests against genuine Boto3 DynamoDB tables & SNS using moto."""
from __future__ import annotations

from services.geo_service import utc_now_iso


def test_dynamodb_tables_and_sns_integration(moto_dynamo_app):
    client = moto_dynamo_app.test_client()
    repo = moto_dynamo_app.extensions["repo"]

    # Verify DynamoDB tables store and query routes and demo positions via Boto3
    routes_resp = client.get("/api/routes")
    assert routes_resp.status_code == 200
    assert routes_resp.get_json()["total"] >= 8

    # Verify live demo tracking reads from DynamoDB BusLocations
    live_resp = client.get("/api/tracking/live?mode=demo&tick=1")
    assert live_resp.status_code == 200
    assert live_resp.get_json()["count"] >= 8

    # Register passenger and subscribe to SNS email topic via moto SNS
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Dynamo Rider",
            "email": "rider@citybus.test",
            "password": "RiderPassword!9",
        },
    )
    assert reg.status_code == 201
    pax_token = reg.get_json()["token"]

    sub = client.post(
        "/api/alerts/subscribe",
        headers={"Authorization": f"Bearer {pax_token}"},
        json={"route_id": "RT-NYC-M15", "email": "rider@citybus.test"},
    )
    assert sub.status_code == 201
    assert sub.get_json()["subscription"]["sns_status"] == "PENDING_CONFIRMATION"

    # Publish admin SNS notification directly through NotificationService
    notif = moto_dynamo_app.extensions["notif_service"].send_admin_notification(
        title="Dynamo SNS Test",
        message="Testing live boto3 SNS publish",
        notification_type="Announcement",
        route_id="RT-NYC-M15",
        bus_id="BUS-101",
        sent_by_admin_id="adm-moto",
    )
    assert notif["delivery_status"] == "Delivered via Amazon SNS"
    assert notif["sns_message_id"]
    assert repo.get("Notifications", {"notification_id": notif["notification_id"]}) is not None
    assert utc_now_iso().endswith("Z")
