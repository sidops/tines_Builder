#!/usr/bin/env python3
"""List all global resources in the tenant."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient
from tabulate import tabulate


def main():
    client = TinesClient()
    resources = client.get_all("/global_resources", "global_resources")

    if not resources:
        print("No resources found.")
        return

    rows = []
    for r in sorted(resources, key=lambda x: x.get("name", "").lower()):
        rows.append([
            r.get("id"),
            r.get("name"),
            r.get("value_type", "—"),
            r.get("access_control_type", "—"),
            "locked" if r.get("locked") else "unlocked",
            r.get("updated_at", "—")[:10] if r.get("updated_at") else "—",
        ])

    print(tabulate(
        rows,
        headers=["ID", "Name", "Type", "Access", "Lock", "Updated"],
        tablefmt="rounded_outline"
    ))
    print(f"\n{len(resources)} resource(s) total.")


if __name__ == "__main__":
    main()
