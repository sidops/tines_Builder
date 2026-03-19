#!/usr/bin/env python3
"""
Update the value of an existing global resource.
Always prints a dry-run summary and requires confirmation before executing.

Usage: python update_resource.py <resource_id> <new_value>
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
        "script": "update_resource",
        "target": description,
        "at": datetime.now(timezone.utc).isoformat(),
    })
    session["last_active"] = datetime.now(timezone.utc).isoformat()
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


def main():
    if len(sys.argv) < 3:
        print("Usage: python update_resource.py <resource_id> <new_value>")
        sys.exit(1)

    resource_id = sys.argv[1]
    new_value = sys.argv[2]

    client = TinesClient()

    resource = client.get(f"/global_resources/{resource_id}")
    resource_name = resource.get("name", f"resource_{resource_id}")
    current_type = resource.get("value_type", "—")

    print("\n── Dry-run summary ──────────────────────────────")
    print(f"  Action      : Update resource")
    print(f"  Resource    : {resource_name} (ID: {resource_id})")
    print(f"  Type        : {current_type}")
    print(f"  New value   : {new_value[:40]}{'...' if len(new_value) > 40 else ''}")
    print(f"  API call    : PUT /api/v1/global_resources/{resource_id}")
    print("─────────────────────────────────────────────────\n")

    confirm = input("Proceed? [y/N] ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        sys.exit(0)

    result = client.put(f"/global_resources/{resource_id}", {"value": new_value})
    print(f"\nUpdated resource: {result.get('name')} (ID: {resource_id})")
    log_action(f"{resource_name} (ID: {resource_id})")


if __name__ == "__main__":
    main()
