#!/usr/bin/env python3
"""
List credentials in the tenant.
Displays names and types only — secret values are never shown.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient
from tabulate import tabulate


def main():
    client = TinesClient()
    credentials = client.get_all("/user_credentials", "user_credentials")

    if not credentials:
        print("No credentials found.")
        return

    rows = []
    for c in sorted(credentials, key=lambda x: x.get("name", "").lower()):
        team = c.get("team", {})
        team_name = team.get("name", "—") if isinstance(team, dict) else "—"
        rows.append([
            c.get("id"),
            c.get("name"),
            c.get("mode", "—"),
            team_name,
            c.get("access_control_type", "—"),
        ])

    print(tabulate(
        rows,
        headers=["ID", "Name", "Type", "Team", "Access"],
        tablefmt="rounded_outline"
    ))
    print(f"\n{len(credentials)} credential(s) total.")
    print("Note: Secret values are never displayed.")


if __name__ == "__main__":
    main()
