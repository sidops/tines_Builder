#!/usr/bin/env python3
"""List all stories in the tenant with key metadata."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient
from tabulate import tabulate


def main():
    client = TinesClient()
    stories = client.get_all("/stories", "stories")

    if not stories:
        print("No stories found.")
        return

    rows = []
    for s in sorted(stories, key=lambda x: x.get("name", "").lower()):
        rows.append([
            s.get("id"),
            s.get("name"),
            s.get("team", {}).get("name", "—") if isinstance(s.get("team"), dict) else "—",
            "enabled" if not s.get("disabled") else "disabled",
            s.get("updated_at", "—")[:10] if s.get("updated_at") else "—",
        ])

    print(tabulate(rows, headers=["ID", "Name", "Team", "Status", "Updated"], tablefmt="rounded_outline"))
    print(f"\n{len(stories)} story/stories total.")


if __name__ == "__main__":
    main()
