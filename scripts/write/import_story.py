#!/usr/bin/env python3
"""
Import a story JSON file into the Tines tenant.

Behaviour:
- If a story with the same name already exists in the team, updates it (versionReplace).
- If no story exists with that name, creates a new one.
- Always shows a diff of added/removed actions before proceeding.
- Requires confirmation via --yes flag (for use by Claude after user approves in conversation)
  or interactive [y/N] prompt if run manually in a terminal.
"""

import sys
import os
import json
import argparse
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
        "script": "import_story",
        "target": description,
        "at": datetime.now(timezone.utc).isoformat(),
    })
    session["last_active"] = datetime.now(timezone.utc).isoformat()
    with open(session_path, "w") as f:
        json.dump(session, f, indent=2)


def find_existing_story(client, name, team_id):
    stories = client.get_all("/stories", "stories")
    for s in stories:
        if s.get("name") == name and s.get("team_id") == team_id:
            return s
    return None


def diff_agents(old_names, new_names):
    old_set = set(old_names)
    new_set = set(new_names)
    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    return added, removed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filepath", help="Path to story JSON file")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip interactive prompt (use after user confirms in conversation)")
    args = parser.parse_args()

    if not os.path.exists(args.filepath):
        print(f"File not found: {args.filepath}")
        sys.exit(1)

    with open(args.filepath) as f:
        story_data = json.load(f)

    story_name = story_data.get("name", os.path.basename(args.filepath))
    new_agents = story_data.get("agents", [])
    new_names = [a["name"] for a in new_agents]

    client = TinesClient()
    team_id = client.resolve_team_id()

    existing = find_existing_story(client, story_name, team_id)
    mode = "versionReplace" if existing else "new"

    print("\n── Import summary ───────────────────────────────")
    if existing:
        print(f"  Action      : Update existing story")
        print(f"  Story name  : {story_name} (ID: {existing['id']})")
    else:
        print(f"  Action      : Create new story")
        print(f"  Story name  : {story_name}")
    print(f"  Team        : {client.team_name} (ID: {team_id})")
    print(f"  Source file : {args.filepath}")

    if existing:
        existing_agents = client.get_all(f"/agents?story_id={existing['id']}", "agents")
        old_names = [a["name"] for a in existing_agents]
        added, removed = diff_agents(old_names, new_names)
        print(f"  Actions     : {len(old_names)} → {len(new_names)}")
        if removed:
            print(f"\n  Removed ({len(removed)}):")
            for name in removed:
                print(f"    - {name}")
        if added:
            print(f"\n  Added ({len(added)}):")
            for name in added:
                print(f"    + {name}")
        if not added and not removed:
            print(f"  Changes     : action names unchanged (options/config modified only)")
    else:
        print(f"  Actions     : {len(new_agents)}")

    print("─────────────────────────────────────────────────\n")

    if not args.yes:
        confirm = input("Proceed? [y/N] ").strip().lower()
        if confirm != "y":
            print("Aborted.")
            sys.exit(0)

    result = client.post("/stories/import", {
        "new_name": story_name,
        "team_id": team_id,
        "data": story_data,
        "mode": mode,
    })

    story_id = result.get("id")
    result_name = result.get("name")
    verb = "Updated" if existing else "Created"
    print(f"{verb}: {result_name} (ID: {story_id})")
    log_action(f"{verb} {result_name} (ID: {story_id})")


if __name__ == "__main__":
    main()
