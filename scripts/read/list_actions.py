#!/usr/bin/env python3
"""List all actions in a story with type, name, and status."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient
from tabulate import tabulate


def main():
    if len(sys.argv) < 2:
        print("Usage: python list_actions.py <story_id>")
        sys.exit(1)

    story_id = sys.argv[1]
    client = TinesClient()

    actions = client.get_all("/actions", "agents", params={"story_id": story_id})

    if not actions:
        print(f"No actions found for story {story_id}.")
        return

    rows = []
    for a in actions:
        rows.append([
            a.get("id"),
            a.get("name"),
            a.get("type", "—"),
            "disabled" if a.get("disabled") else "enabled",
        ])

    print(tabulate(rows, headers=["ID", "Name", "Type", "Status"], tablefmt="rounded_outline"))
    print(f"\n{len(actions)} action(s) in story {story_id}.")


if __name__ == "__main__":
    main()
