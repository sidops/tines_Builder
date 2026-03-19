#!/usr/bin/env python3
"""
Delete a global resource from the Tines tenant.
Always prints a dry-run summary and requires TWO confirmations before executing.

Usage: python delete_resource.py <resource_id>
"""

import sys
import os
import json
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient

SESSION_FILE = os.path.join(os.path.dirname(__file__), "../../sessions/current/session.json")


def log_action(description):
    session_path = os.path.normpath(SESSION_FILE)
    if not os.path.exists(session_path):
        return
    with open(session_path) as f:
        session = json.load(f)
    session.setdefault("actions_taken", []).append({
        "type": "write",
        "script": "delete_resource",
        "target": description,
        "at": datetime.now(timezone.utc).isoformat(),
    })
    session["last_active"] = datetime.now(timezone.utc).isoformat()
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


def main():
    if len(sys.argv) < 2:
        print("Usage: python delete_resource.py <resource_id>")
        sys.exit(1)

    resource_id = sys.argv[1]
    client = TinesClient()

    resource = client.get(f"/global_resources/{resource_id}")
    resource_name = resource.get("name", f"resource_{resource_id}")
    resource_type = resource.get("value_type", "—")

    print("\n── Dry-run summary ──────────────────────────────")
    print(f"  Action      : DELETE resource (IRREVERSIBLE)")
    print(f"  Resource    : {resource_name} (ID: {resource_id})")
    print(f"  Type        : {resource_type}")
    print(f"  API call    : DELETE /api/v1/global_resources/{resource_id}")
    print("─────────────────────────────────────────────────\n")
    print("WARNING: This action cannot be undone. Any actions referencing")
    print(f"         RESOURCE.{resource_name} will break after deletion.\n")

    confirm1 = input("Are you sure? [y/N] ").strip().lower()
    if confirm1 != "y":
        print("Aborted.")
        sys.exit(0)

    confirm2 = input(f"Type the resource name to confirm [{resource_name}]: ").strip()
    if confirm2 != resource_name:
        print(f"Name mismatch. Aborted.")
        sys.exit(0)

    status = client.delete(f"/global_resources/{resource_id}")
    if status in (200, 204):
        print(f"\nDeleted resource: {resource_name} (ID: {resource_id})")
        log_action(f"{resource_name} (ID: {resource_id})")
    else:
        print(f"\nUnexpected response status: {status}")


if __name__ == "__main__":
    main()
