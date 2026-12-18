"""DynamoDB table definitions, GSIs, and TTL specifications."""
from __future__ import annotations

from typing import Any


def get_table_definitions(prefix: str = "CityBus_") -> list[dict[str, Any]]:
    """Return CreateTable parameter dicts for all core and upgraded tables."""
    return [
        {
            "TableName": f"{prefix}Passengers",
            "KeySchema": [{"AttributeName": "passenger_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "passenger_id", "AttributeType": "S"},
                {"AttributeName": "email", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "email-index",
                    "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}AdminUsers",
            "KeySchema": [{"AttributeName": "admin_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "admin_id", "AttributeType": "S"},
                {"AttributeName": "email", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "email-index",
                    "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}Routes",
            "KeySchema": [{"AttributeName": "route_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "route_id", "AttributeType": "S"},
                {"AttributeName": "country", "AttributeType": "S"},
                {"AttributeName": "city", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "country-city-index",
                    "KeySchema": [
                        {"AttributeName": "country", "KeyType": "HASH"},
                        {"AttributeName": "city", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}Buses",
            "KeySchema": [{"AttributeName": "bus_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "bus_id", "AttributeType": "S"},
                {"AttributeName": "route_id", "AttributeType": "S"},
                {"AttributeName": "bus_number", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "route-index",
                    "KeySchema": [{"AttributeName": "route_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "bus-number-index",
                    "KeySchema": [{"AttributeName": "bus_number", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}BusDevices",
            "KeySchema": [{"AttributeName": "device_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "device_id", "AttributeType": "S"},
                {"AttributeName": "bus_id", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "bus-index",
                    "KeySchema": [{"AttributeName": "bus_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}BusLocations",
            "KeySchema": [
                {"AttributeName": "bus_id", "KeyType": "HASH"},
                {"AttributeName": "timestamp", "KeyType": "RANGE"},
            ],
            "AttributeDefinitions": [
                {"AttributeName": "bus_id", "AttributeType": "S"},
                {"AttributeName": "timestamp", "AttributeType": "S"},
                {"AttributeName": "location_source", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "source-index",
                    "KeySchema": [
                        {"AttributeName": "location_source", "KeyType": "HASH"},
                        {"AttributeName": "timestamp", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
            "_ttl_attribute": "ttl_epoch",
        },
        {
            "TableName": f"{prefix}BusSchedules",
            "KeySchema": [{"AttributeName": "schedule_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "schedule_id", "AttributeType": "S"},
                {"AttributeName": "bus_id", "AttributeType": "S"},
                {"AttributeName": "route_id", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "bus-index",
                    "KeySchema": [{"AttributeName": "bus_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "route-index",
                    "KeySchema": [{"AttributeName": "route_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}AlertSubscriptions",
            "KeySchema": [{"AttributeName": "subscription_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "subscription_id", "AttributeType": "S"},
                {"AttributeName": "passenger_id", "AttributeType": "S"},
                {"AttributeName": "route_id", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "passenger-index",
                    "KeySchema": [{"AttributeName": "passenger_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
                {
                    "IndexName": "route-index",
                    "KeySchema": [{"AttributeName": "route_id", "KeyType": "HASH"}],
                    "Projection": {"ProjectionType": "ALL"},
                },
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}Notifications",
            "KeySchema": [{"AttributeName": "notification_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "notification_id", "AttributeType": "S"},
            ],
            "BillingMode": "PAY_PER_REQUEST",
        },
        {
            "TableName": f"{prefix}AdminAuditLogs",
            "KeySchema": [{"AttributeName": "log_id", "KeyType": "HASH"}],
            "AttributeDefinitions": [
                {"AttributeName": "log_id", "AttributeType": "S"},
                {"AttributeName": "admin_id", "AttributeType": "S"},
                {"AttributeName": "timestamp", "AttributeType": "S"},
            ],
            "GlobalSecondaryIndexes": [
                {
                    "IndexName": "admin-index",
                    "KeySchema": [
                        {"AttributeName": "admin_id", "KeyType": "HASH"},
                        {"AttributeName": "timestamp", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
            "BillingMode": "PAY_PER_REQUEST",
            "_ttl_attribute": "ttl_epoch",
        },
    ]
