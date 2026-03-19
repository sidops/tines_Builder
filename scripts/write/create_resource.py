#!/usr/bin/env python3
"""
Create a global resource in the Tines tenant.
Always prints a dry-run summary and requires confirmation before executing.

Usage: python create_resource.py <name> <value> <type>
Types: TEXT, JWT, OAUTH_2, AWS, HTTP_REQUEST, MUTUAL_TLS, MULTI_REQUEST
"""

import sys
import os
import json
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient

SESSION_FILE = os.path.join(os.path.dirname(__file__), "../../sessions/current/session.json")
VALID_TYPES = ["TEXT", "JWT", "OAUTH_2", "AWS", "HTTP_REQUEST", "MUTUAL_TLS", "MULTI_REQUEST"]


def log_action(description):
    session_path = os.path.normpath(SESSION_FILE)
    if not os.path.exists(session_path):
        return
    with open(session_path) as f:
        session = json.load(f)
    session.setdefault("actions_taken", []).append({
        "type": "write",
        "script": "create_resource",
        "target": description,
        "at": datetime.now(timezone.utc).isoformat(),
    })
    session["last_active"] = datetime.now(timezone.utc).isoformat()
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


def main():
    if len(sys.argv) < 4:
        print("Usage: python create_resource.py <name> <value> <type>")
        print(f"Valid types: {', '.join(VALID_TYPES)}")
        sys.exit(1)

    name = sys.argv[1]
    value = sys.argv[2]
    resource_type = sys.argv[3].upper()

    if resource_type not in VALID_TYPES:
        print(f"Invalid type '{resource_type}'. Valid types: {', '.join(VALID_TYPES)}")
        sys.exit(1)

    client = TinesClient()
    team_id = client.resolve_team_id()

    print("\n── Dry-run summary ──────────────────────────────")
    print(f"  Action      : Create resource")
    print(f"  Name        : {name}")
    print(f"  Type        : {resource_type}")
    print(f"  Value       : {value[:40]}{'...' if len(value) > 40 else ''}")
    print(f"  Team        : {client.team_name} (ID: {team_id})")
    print(f"  API call    : POST /api/v1/global_resources")
    print("─────────────────────────────────────────────────\n")

    confirm = input("Proceed? [y/N] ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        sys.exit(0)

    result = client.post("/global_resources", {
        "name": name,
        "value": value,
        "value_type": resource_type,
        "team_id": team_id,
    })

    created_id = result.get("id")
    created_name = result.get("name")
    print(f"\nCreated resource: {created_name} (ID: {created_id})")
    log_action(f"{created_name} (ID: {created_id})")


if __name__ == "__main__":
    main()
