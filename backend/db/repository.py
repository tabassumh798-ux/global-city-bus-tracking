"""Unified data repository supporting AWS DynamoDB (via Boto3) and local JSON persistence."""
from __future__ import annotations

import json
import os
import threading
from typing import Any

from boto3.dynamodb.conditions import Key

from config import Config
from db.dynamo_client import (
    create_dynamodb_resource,
    from_dynamo_compatible,
    to_dynamo_compatible,
)

TABLE_NAMES = (
    "Passengers",
    "AdminUsers",
    "Routes",
    "Buses",
    "BusDevices",
    "BusLocations",
    "BusSchedules",
    "AlertSubscriptions",
    "Notifications",
    "AdminAuditLogs",
)


class LocalJsonBackend:
    """Thread-safe JSON-backed table store mimicking DynamoDB key/GSI access for local dev."""

    def __init__(self, file_path: str) -> None:
        self._file_path = file_path
        self._lock = threading.RLock()
        self._tables: dict[str, list[dict[str, Any]]] = {t: [] for t in TABLE_NAMES}
        self._load()

    def _load(self) -> None:
        os.makedirs(os.path.dirname(self._file_path), exist_ok=True)
        if os.path.exists(self._file_path):
            with open(self._file_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            for name in TABLE_NAMES:
                self._tables[name] = raw.get(name, [])
        else:
            self._flush()

    def _flush(self) -> None:
        os.makedirs(os.path.dirname(self._file_path), exist_ok=True)
        tmp_path = f"{self._file_path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(self._tables, fh, indent=2)
        os.replace(tmp_path, self._file_path)

    def put_item(self, table: str, item: dict[str, Any], key_fields: tuple[str, ...]) -> dict[str, Any]:
        with self._lock:
            rows = self._tables[table]
            idx = next(
                (i for i, r in enumerate(rows) if all(r.get(k) == item.get(k) for k in key_fields)),
                None,
            )
            stored = dict(item)
            if idx is None:
                rows.append(stored)
            else:
                rows[idx] = stored
            self._flush()
            return dict(stored)

    def get_item(self, table: str, key: dict[str, Any]) -> dict[str, Any] | None:
        with self._lock:
            for row in self._tables[table]:
                if all(row.get(k) == v for k, v in key.items()):
                    return dict(row)
            return None

    def delete_item(self, table: str, key: dict[str, Any]) -> bool:
        with self._lock:
            before = len(self._tables[table])
            self._tables[table] = [
                r for r in self._tables[table] if not all(r.get(k) == v for k, v in key.items())
            ]
            deleted = len(self._tables[table]) != before
            if deleted:
                self._flush()
            return deleted

    def scan(self, table: str) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(r) for r in self._tables[table]]

    def query_eq(
        self,
        table: str,
        field: str,
        value: Any,
        sort_field: str | None = None,
        descending: bool = False,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        with self._lock:
            items = [dict(r) for r in self._tables[table] if r.get(field) == value]
            if sort_field:
                items.sort(key=lambda r: r.get(sort_field, ""), reverse=descending)
            if limit is not None:
                items = items[:limit]
            return items


class DynamoRepository:
    """Repository abstracting DynamoDB Boto3 operations and LocalJsonBackend uniformly."""

    def __init__(self, config: Config, dynamodb_resource=None) -> None:
        self.config = config
        self.prefix = config.DYNAMODB_TABLE_PREFIX
        self.use_dynamo = config.STORAGE_BACKEND == "dynamodb" or dynamodb_resource is not None
        if self.use_dynamo:
            self.ddb = dynamodb_resource or create_dynamodb_resource(config)
            self.local = None
        else:
            self.ddb = None
            self.local = LocalJsonBackend(config.LOCAL_STORE_PATH)

    def _table(self, name: str):
        return self.ddb.Table(f"{self.prefix}{name}")

    def _paginate_scan(self, table_name: str) -> list[dict[str, Any]]:
        tbl = self._table(table_name)
        items: list[dict[str, Any]] = []
        resp = tbl.scan()
        items.extend(resp.get("Items", []))
        while "LastEvaluatedKey" in resp:
            resp = tbl.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
            items.extend(resp.get("Items", []))
        return [from_dynamo_compatible(x) for x in items]

    def _query_ddb(
        self,
        table_name: str,
        key_expr,
        index_name: str | None = None,
        scan_forward: bool = True,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        tbl = self._table(table_name)
        kwargs: dict[str, Any] = {
            "KeyConditionExpression": key_expr,
            "ScanIndexForward": scan_forward,
        }
        if index_name:
            kwargs["IndexName"] = index_name
        if limit is not None:
            kwargs["Limit"] = limit
        items: list[dict[str, Any]] = []
        resp = tbl.query(**kwargs)
        items.extend(resp.get("Items", []))
        while "LastEvaluatedKey" in resp and (limit is None or len(items) < limit):
            kwargs["ExclusiveStartKey"] = resp["LastEvaluatedKey"]
            resp = tbl.query(**kwargs)
            items.extend(resp.get("Items", []))
        if limit is not None:
            items = items[:limit]
        return [from_dynamo_compatible(x) for x in items]

    # ---------- Generic helpers ----------
    def put(self, table: str, item: dict[str, Any], key_fields: tuple[str, ...]) -> dict[str, Any]:
        if self.use_dynamo:
            self._table(table).put_item(Item=to_dynamo_compatible(item))
            return dict(item)
        return self.local.put_item(table, item, key_fields)

    def get(self, table: str, key: dict[str, Any]) -> dict[str, Any] | None:
        if self.use_dynamo:
            resp = self._table(table).get_item(Key=to_dynamo_compatible(key))
            item = resp.get("Item")
            return from_dynamo_compatible(item) if item else None
        return self.local.get_item(table, key)

    def delete(self, table: str, key: dict[str, Any]) -> bool:
        if self.use_dynamo:
            resp = self._table(table).delete_item(
                Key=to_dynamo_compatible(key), ReturnValues="ALL_OLD"
            )
            return "Attributes" in resp
        return self.local.delete_item(table, key)

    def list_all(self, table: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._paginate_scan(table)
        return self.local.scan(table)

    # ---------- Domain-specific indexed queries ----------
    def get_passenger_by_email(self, email: str) -> dict[str, Any] | None:
        email_norm = email.strip().lower()
        if self.use_dynamo:
            rows = self._query_ddb(
                "Passengers", Key("email").eq(email_norm), index_name="email-index", limit=1
            )
            return rows[0] if rows else None
        rows = self.local.query_eq("Passengers", "email", email_norm, limit=1)
        return rows[0] if rows else None

    def get_admin_by_email(self, email: str) -> dict[str, Any] | None:
        email_norm = email.strip().lower()
        if self.use_dynamo:
            rows = self._query_ddb(
                "AdminUsers", Key("email").eq(email_norm), index_name="email-index", limit=1
            )
            return rows[0] if rows else None
        rows = self.local.query_eq("AdminUsers", "email", email_norm, limit=1)
        return rows[0] if rows else None

    def get_buses_by_route(self, route_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb("Buses", Key("route_id").eq(route_id), index_name="route-index")
        return self.local.query_eq("Buses", "route_id", route_id)

    def get_schedules_by_bus(self, bus_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb("BusSchedules", Key("bus_id").eq(bus_id), index_name="bus-index")
        return self.local.query_eq("BusSchedules", "bus_id", bus_id)

    def get_schedules_by_route(self, route_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb(
                "BusSchedules", Key("route_id").eq(route_id), index_name="route-index"
            )
        return self.local.query_eq("BusSchedules", "route_id", route_id)

    def get_devices_by_bus(self, bus_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb("BusDevices", Key("bus_id").eq(bus_id), index_name="bus-index")
        return self.local.query_eq("BusDevices", "bus_id", bus_id)

    def get_bus_location_history(self, bus_id: str, limit: int = 50) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb(
                "BusLocations",
                Key("bus_id").eq(bus_id),
                scan_forward=False,
                limit=limit,
            )
        return self.local.query_eq(
            "BusLocations", "bus_id", bus_id, sort_field="timestamp", descending=True, limit=limit
        )

    def get_latest_bus_location(self, bus_id: str) -> dict[str, Any] | None:
        rows = self.get_bus_location_history(bus_id, limit=1)
        return rows[0] if rows else None

    def get_subscriptions_by_passenger(self, passenger_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb(
                "AlertSubscriptions",
                Key("passenger_id").eq(passenger_id),
                index_name="passenger-index",
            )
        return self.local.query_eq("AlertSubscriptions", "passenger_id", passenger_id)

    def get_subscriptions_by_route(self, route_id: str) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb(
                "AlertSubscriptions",
                Key("route_id").eq(route_id),
                index_name="route-index",
            )
        return self.local.query_eq("AlertSubscriptions", "route_id", route_id)

    def get_audit_logs_by_admin(self, admin_id: str, limit: int = 100) -> list[dict[str, Any]]:
        if self.use_dynamo:
            return self._query_ddb(
                "AdminAuditLogs",
                Key("admin_id").eq(admin_id),
                index_name="admin-index",
                scan_forward=False,
                limit=limit,
            )
        return self.local.query_eq(
            "AdminAuditLogs",
            "admin_id",
            admin_id,
            sort_field="timestamp",
            descending=True,
            limit=limit,
        )
