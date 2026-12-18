"""Create all DynamoDB tables, GSIs, and TTL attributes for Global City Bus Tracking."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import Config
from db.dynamo_client import create_dynamodb_resource, ensure_tables_exist


def main() -> None:
    cfg = Config()
    ddb = create_dynamodb_resource(cfg)
    created = ensure_tables_exist(ddb, prefix=cfg.DYNAMODB_TABLE_PREFIX)
    if created:
        print(f"Created DynamoDB tables: {', '.join(created)}")
    else:
        print("All DynamoDB tables already exist.")


if __name__ == "__main__":
    main()
