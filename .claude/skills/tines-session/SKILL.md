Manage sessions — view current session, archive it, browse history, or restore a past session.

Usage:
  /tines-session           — Show current session summary
  /tines-session archive   — Archive current session and start fresh
  /tines-session history   — List all archived sessions
  /tines-session restore <session_id>  — Restore exports from an archived session

---

## /tines-session (no args)

1. Read `sessions/current/session.json`
2. Read `sessions/current/context.md`
3. List files in `sessions/current/exports/`
4. Print a formatted summary:

---
## Current Session
Session ID: <session_id>
Started: <started_at>
Last active: <last_active>

Summary: <summary>

Work in progress:
  Type: <type>
  Story: <story_name> (<story_id>)
  Status: <status>

Actions taken this session (<n> total):
  [read]  export_story → Alert Triage (123) at 14:32
  [write] update_resource → api_base_url (456) at 14:45
  ...

Exports in this session:
  sessions/current/exports/alert_triage.json
  sessions/current/exports/ip_enrichment.json

Context:
<context.md contents>
---

---

## /tines-session archive

1. Read `sessions/current/session.json` to get the session_id
2. Generate archive folder name: `YYYY-MM-DD_HHMMSS` from `started_at`
3. Move `sessions/current/` contents to `sessions/archive/<timestamp>/`:
   - Copy `session.json`, `context.md`, and all files in `exports/` to the archive folder
   - Update `sessions/current/session.json` to empty/none state
   - Update `sessions/current/context.md` to blank state
   - Clear `sessions/current/exports/`
4. Print: "Session archived to sessions/archive/<timestamp>/. Starting fresh."

Use the Write tool to create archive files and the Edit tool to reset current session files. Do not use Bash rm commands.

---

## /tines-session history

1. List all folders in `sessions/archive/`
2. For each folder, read `session.json`
3. Print a table:

---
## Session History

| Session ID         | Started             | Summary                              | Actions |
|--------------------|---------------------|--------------------------------------|---------|
| 2026-03-19_143022  | 2026-03-19 14:30    | Reviewed Alert Triage story          | 4       |
| 2026-03-18_091500  | 2026-03-18 09:15    | Built IP Enrichment sub-story        | 7       |
---

---

## /tines-session restore <session_id>

1. Find `sessions/archive/<session_id>/`
2. Copy all files from `sessions/archive/<session_id>/exports/` into `sessions/current/exports/`
3. Print: "Restored <n> exports from session <session_id> to sessions/current/exports/"
4. List the restored files
5. Note: this does not restore the session context — it only makes the exports available for reference
