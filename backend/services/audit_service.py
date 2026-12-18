"""Administrator audit logging service."""
from __future__ import annotations

import datetime as dt
import uuid
from typing import Any

from db.repository import DynamoRepository
from services.geo_service import utc_now


def record_audit_log(
    repo: DynamoRepository,
    admin_user: dict[str, Any],
    action: str,
    affected_resource: str,
    result: str = "SUCCESS",
    details: str = "",
) -> dict[str, Any]:
    """Persist an immutable entry into AdminAuditLogs."""
    now = utc_now()
    entry = {
        "log_id": f"log-{uuid.uuid4().hex[:12]}",
        "admin_id": admin_user.get("admin_id", "unknown"),
        "admin_email": admin_user.get("email", ""),
        "admin_role": admin_user.get("role", ""),
        "action": action,
        "affected_resource": affected_resource,
        "timestamp": now.isoformat().replace("+00:00", "Z"),
        "result": result,
        "details": details,
        "ttl_epoch": int((now + dt.timedelta(days=90)).timestamp()),
    }
    repo.put("AdminAuditLogs", entry, ("log_id",))
    return entry
