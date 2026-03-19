Generate a new Tines story JSON scaffold from a plain-English description.

Usage: /tines-build <description>

Steps:
1. Read `knowledge/story_schema.md`, `knowledge/action_types.md`, `knowledge/connections_and_flow.md`, `knowledge/formulas.md`
2. Ask the user any clarifying questions needed before generating (trigger type, external APIs, expected inputs/outputs, error handling requirements)
3. Update `sessions/current/session.json` with work_in_progress (type: "build", story_name: <inferred name>, status: "in_progress")
4. Generate the story JSON following these rules:

### Generation Rules

**GUIDs**: Generate valid UUID v4 format for every action and use consistently in links[] and entry/exit fields.

**Slugs**: Derive from action name — lowercase, spaces and special characters → underscores.

**links[]**: Every connection must use action GUIDs (not names). Double-check all source_id and receiver_id values match actual agent GUIDs.

**entry_agent_guid**: Set to the first action's GUID.

**exit_agent_guids**: Set to the last action(s) GUID. Always populate this.

**diagram_layout**: Position actions in a readable grid. Start at x=100, y=200. Step x +300 for each sequential step. Step y +200 for each branch.

**Error handling**: Every HTTP Request action must have `emit_failure_event: "on_error_response"`. Every Trigger must have `emit_no_match: true`.

**Credentials**: Reference secrets as `<<CREDENTIAL.name>>` — never hardcode.

**Resources**: Reference config values as `<<RESOURCE.name>>` — never hardcode URLs or thresholds.

**monitor_failures**: Always `true`.

**keep_events_for**: Default `86400` (24 hours) unless the description implies different volume.

**send_to_story_enabled**: Set to `true` so the story can be called as a sub-story if needed.

5. Save the generated JSON to `sessions/current/exports/draft_<slugified_name>.json`
6. Print a build summary:
   - File saved to: <path>
   - Actions created: list of name + type
   - Connections: describe the flow in plain English
   - Assumptions made: list any assumptions about APIs, credentials, etc.
   - Known gaps: fields that need to be filled in (credential names, resource names, specific URLs)
7. Update `sessions/current/context.md` and `sessions/current/session.json`
8. Remind the user: review the file before importing. To import, run:
   `python scripts/write/import_story.py sessions/current/exports/draft_<name>.json`

Do NOT import the story automatically. The user must review and confirm first.
