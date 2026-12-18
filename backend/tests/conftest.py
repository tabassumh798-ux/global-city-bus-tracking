"""Pytest fixtures for isolated Flask app + local/moto DynamoDB testing."""
from __future__ import annotations

import os
import sys
import uuid

import boto3
import pytest
from moto import mock_aws

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from config import Config
from db.dynamo_client import ensure_tables_exist
from extensions import rate_limiter
from scripts.seed_demo_data import seed_all
from services.auth_service import hash_password, revoked_tokens
from services.geo_service import utc_now_iso


@pytest.fixture()
def test_app(tmp_path):
    rate_limiter.reset()
    revoked_tokens.clear()
    cfg = Config(
        STORAGE_BACKEND="local",
        LOCAL_STORE_PATH=str(tmp_path / "test_store.json"),
        PASSENGER_JWT_SECRET="test-passenger-secret-at-least-32-bytes-long",
        ADMIN_JWT_SECRET="test-admin-secret-at-least-32-bytes-long-key",
        SNS_USE_MOCK=True,
        GPS_MAX_AGE_SECONDS=300,
        GPS_OUTDATED_THRESHOLD_SECONDS=180,
    )
    app = create_app(config=cfg)
    repo = app.extensions["repo"]
    seed_all(repo)

    # Create test admins (Super Admin, Transport Admin, GPS Operator) without hardcoded prod secrets
    for role, email in (
        ("Super Admin", "super@citybus.test"),
        ("Transport Admin", "transport@citybus.test"),
        ("GPS Operator", "gps@citybus.test"),
    ):
        repo.put(
            "AdminUsers",
            {
                "admin_id": f"adm-{uuid.uuid4().hex[:8]}",
                "full_name": f"Test {role}",
                "email": email,
                "password_hash": hash_password("StrongTestPass!2026"),
                "role": role,
                "account_status": "active",
                "created_at": utc_now_iso(),
            },
            ("admin_id",),
        )
    return app


@pytest.fixture()
def client(test_app):
    return test_app.test_client()


def login_admin(client, email: str = "super@citybus.test") -> str:
    resp = client.post(
        "/api/admin/login",
        json={"email": email, "password": "StrongTestPass!2026"},
    )
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()["token"]


@pytest.fixture()
def moto_dynamo_app():
    """Spin up genuine Boto3 DynamoDB tables & SNS topic inside moto mock_aws."""
    with mock_aws():
        ddb = boto3.resource("dynamodb", region_name="us-east-1")
        ensure_tables_exist(ddb, prefix="TestBus_")
        sns = boto3.client("sns", region_name="us-east-1")
        topic_arn = sns.create_topic(Name="city-bus-alerts")["TopicArn"]
        cfg = Config(
            STORAGE_BACKEND="dynamodb",
            DYNAMODB_TABLE_PREFIX="TestBus_",
            PASSENGER_JWT_SECRET="moto-pax-secret-at-least-32-bytes-long-key",
            ADMIN_JWT_SECRET="moto-adm-secret-at-least-32-bytes-long-key",
            SNS_TOPIC_ARN=topic_arn,
            SNS_USE_MOCK=False,
        )
        app = create_app(config=cfg, dynamodb_resource=ddb, sns_client=sns)
        seed_all(app.extensions["repo"])
        yield app
