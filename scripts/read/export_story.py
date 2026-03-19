#!/usr/bin/env python3
"""
Export a story by ID and save it to sessions/current/exports/<story_name>.json.
Also updates sessions/current/session.json with the export action.
"""

import sys
import os
import json
import re
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient

SESSION_FILE = os.path.join(os.path.dirname(__file__), "../../sessions/current/session.json")
EXPORTS_DIR = os.path.join(os.path.dirname(__file__), "../../sessions/current/exports")


def slugify(name):
    name = name.lower().strip()
    name = re.sub(r"[^\w\s-]", "", name)
    name = re.sub(r"[\s_-]+", "_", name)
    return name


def log_action(story_name, story_id):
    session_path = os.path.normpath(SESSION_FILE)
    if not os.path.exists(session_path):
        return
    with open(session_path) as f:
        session = json.load(f)
    session.setdefault("actions_taken", []).append({
        "type": "read",
        "script": "export_story",
        "target": f"{story_name} ({story_id})",
        "at": datetime.now(timezone.utc).isoformat(),
    })
    session["last_active"] = datetime.now(timezone.utc).isoformat()
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


def main():
    if len(sys.argv) < 2:
        print("Usage: python export_story.py <story_id>")
        sys.exit(1)

    story_id = sys.argv[1]
    client = TinesClient()

    story_meta = client.get(f"/stories/{story_id}")
    story_name = story_meta.get("name", f"story_{story_id}")

    export_data = client.get(f"/stories/{story_id}/export")

    os.makedirs(os.path.normpath(EXPORTS_DIR), exist_ok=True)
    filename = f"{slugify(story_name)}.json"
    filepath = os.path.normpath(os.path.join(EXPORTS_DIR, filename))

    with open(filepath, "w") as f:
        json.dump(export_data, f, indent=2)

    print(f"Exported: {story_name} (ID: {story_id})")
    print(f"Saved to: {filepath}")

    log_action(story_name, story_id)


if __name__ == "__main__":
    main()
