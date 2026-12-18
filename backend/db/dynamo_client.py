"""Boto3 DynamoDB and SNS client helpers plus Decimal conversion utilities."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

import boto3
from botocore.exceptions import ClientError

from config import Config
from db.schemas import get_table_definitions


def to_dynamo_compatible(value: Any) -> Any:
    """Recursively convert floats to Decimal for DynamoDB serialization."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: to_dynamo_compatible(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [to_dynamo_compatible(v) for v in value]
    return value


def from_dynamo_compatible(value: Any) -> Any:
    """Recursively convert Decimal back to int/float for JSON responses."""
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    if isinstance(value, dict):
        return {k: from_dynamo_compatible(v) for k, v in value.items()}
    if isinstance(value, list):
        return [from_dynamo_compatible(v) for v in value]
    return value


def create_dynamodb_resource(config: Config):
    """Instantiate a boto3 DynamoDB service resource."""
    kwargs: dict[str, Any] = {"region_name": config.AWS_REGION}
    if config.DYNAMODB_ENDPOINT_URL:
        kwargs["endpoint_url"] = config.DYNAMODB_ENDPOINT_URL
    return boto3.resource("dynamodb", **kwargs)


def create_sns_client(config: Config):
    """Instantiate a boto3 SNS client."""
    return boto3.client("sns", region_name=config.AWS_REGION)


def ensure_tables_exist(dynamodb_resource, prefix: str = "CityBus_") -> list[str]:
    """Create any missing DynamoDB tables and configure TTL where defined."""
    client = dynamodb_resource.meta.client
    existing = set(client.list_tables().get("TableNames", []))
    created: list[str] = []

    for definition in get_table_definitions(prefix):
        spec = dict(definition)
        ttl_attr = spec.pop("_ttl_attribute", None)
        table_name = spec["TableName"]
        if table_name not in existing:
            client.create_table(**spec)
            waiter = client.get_waiter("table_exists")
            waiter.wait(TableName=table_name)
            created.append(table_name)
            if ttl_attr:
                try:
                    client.update_time_to_live(
                        TableName=table_name,
                        TimeToLiveSpecification={
                            "Enabled": True,
                            "AttributeName": ttl_attr,
                        },
                    )
                except ClientError:
                    # DynamoDB Local or older emulators may not support TTL updates
                    pass
    return created
