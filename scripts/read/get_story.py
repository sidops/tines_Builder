#!/usr/bin/env python3
"""Get full story detail by ID and pretty-print as JSON."""

import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from lib.client import TinesClient


def main():
    if len(sys.argv) < 2:
        print("Usage: python get_story.py <story_id>")
        sys.exit(1)

    story_id = sys.argv[1]
    client = TinesClient()
    story = client.get(f"/stories/{story_id}")
    print(json.dumps(story, indent=2))


if __name__ == "__main__":
    main()
