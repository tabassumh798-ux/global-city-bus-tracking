"""Securely bootstrap an initial Super Admin account without hardcoded credentials."""
from __future__ import annotations

import argparse
import getpass
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import Config
from db.repository import DynamoRepository
from services.auth_service import ADMIN_ROLES, hash_password
from services.geo_service import utc_now_iso


def main() -> None:
    parser = argparse.ArgumentParser(description="Create initial City Bus administrator")
    parser.add_argument("--email", default=os.getenv("BOOTSTRAP_ADMIN_EMAIL", ""))
    parser.add_argument("--name", default=os.getenv("BOOTSTRAP_ADMIN_NAME", "Global Super Admin"))
    parser.add_argument("--role", default="Super Admin", choices=ADMIN_ROLES)
    args = parser.parse_args()

    email = args.email.strip().lower()
    if not email:
        email = input("Admin Email: ").strip().lower()
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
    if not password:
        password = getpass.getpass("Admin Password (min 10 chars): ")

    if not email or len(password) < 10:
        print("ERROR: Valid email and password (>= 10 characters) are required.", file=sys.stderr)
        sys.exit(1)

    cfg = Config()
    repo = DynamoRepository(cfg)
    if repo.get_admin_by_email(email):
        print(f"Admin account already exists for {email}.")
        return

    admin_record = {
        "admin_id": f"adm-{uuid.uuid4().hex[:10]}",
        "full_name": args.name,
        "email": email,
        "password_hash": hash_password(password),
        "role": args.role,
        "account_status": "active",
        "created_at": utc_now_iso(),
    }
    repo.put("AdminUsers", admin_record, ("admin_id",))
    print(f"Successfully provisioned {args.role} account: {email} (id={admin_record['admin_id']})")


if __name__ == "__main__":
    main()
