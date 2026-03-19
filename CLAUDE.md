# Tines Builder

This project helps build, review, and improve Tines automations.
All interaction with the Tines API goes through the scripts in `scripts/`. Read operations
are safe to run freely. Write operations always require explicit user confirmation.

---

## Environment

All credentials and configuration are loaded from `.env`. Never hardcode these values.

| Variable | Description |
|---|---|
| `TINES_TENANT_DOMAIN` | Tenant domain, e.g. `yourorg.tines.com` |
| `TINES_API_KEY` | Bearer token for API authentication |
| `TINES_TEAM_NAME` | Team name used to resolve team_id |

Install dependencies before first use:
```
pip install -r requirements.txt
```

---

## Session Management — REQUIRED ON EVERY NEW CONVERSATION

At the start of every new conversation, before doing anything else:

1. Read `sessions/current/session.json`
2. If `status` is `"active"`:
   - Read `sessions/current/context.md`
   - Ask the user: *"I found a session from [started_at] — [summary]. Would you like to continue where we left off, or start a fresh session?"*
   - **Continue**: load context, reference exports in `sessions/current/exports/`, resume `work_in_progress`
   - **Fresh**: archive the current session (move `sessions/current/` to `sessions/archive/YYYY-MM-DD_HHMMSS/`, recreate empty `sessions/current/` structure), then start new session
3. If `status` is `"none"` or file is empty: create a new session (set `session_id` to current timestamp, `started_at`, `status: "active"`, `last_active`)

### Maintaining Session State

Update `sessions/current/session.json` after every meaningful action:
- Add an entry to `actions_taken` for every script run (read or write)
- Update `last_active` to current timestamp
- Update `summary` to reflect the most recent focus
- Update `work_in_progress` when starting or completing a task

Update `sessions/current/context.md` after every meaningful action:
- Write a narrative summary of what has been done
- Note key findings (issues found, decisions made)
- Note what is currently in progress
- Note any pending decisions or next steps

### `session.json` Schema

```json
{
  "session_id": "YYYY-MM-DD_HHMMSS",
  "started_at": "ISO 8601",
  "last_active": "ISO 8601",
  "status": "active",
  "summary": "One-line description of current focus",
  "work_in_progress": {
    "type": "review | build | audit | explore",
    "story_id": "123",
    "story_name": "Alert Triage",
    "status": "in_progress | paused | complete"
  },
  "actions_taken": [
    {
      "type": "read | write",
      "script": "script_name",
      "target": "human readable description",
      "at": "ISO 8601"
    }
  ]
}
```

---

## Read / Write Rule

**Read scripts** (`scripts/read/`) are safe to run at any time without asking. Run them freely to gather information.

**Write scripts** (`scripts/write/`) modify the Tines tenant. Before running any write script:
1. Explain clearly what the script will do and why
2. Show the user the exact command that will be run, including what will change
3. Wait for explicit confirmation before proceeding
4. Run the script with the `--yes` flag so it does not block on an interactive stdin prompt

Note: `--yes` only skips the redundant in-terminal prompt. The real confirmation gate is step 3 above — always get explicit user approval in the conversation first.

Write operations, in order of risk:
- `create_resource.py` — adds a new resource (low risk, reversible)
- `update_resource.py` — changes an existing resource value (medium risk, reversible)
- `import_story.py` — imports a story into the tenant (medium risk, reversible)
- `delete_resource.py` — permanently deletes a resource (high risk, irreversible)

---

## Script Reference

### Read Scripts

| Script | Usage | Description |
|---|---|---|
| `list_stories.py` | `python scripts/read/list_stories.py` | All stories: ID, name, team, status, updated |
| `get_story.py` | `python scripts/read/get_story.py <id>` | Full story detail as JSON |
| `export_story.py` | `python scripts/read/export_story.py <id>` | Export to `sessions/current/exports/` |
| `list_actions.py` | `python scripts/read/list_actions.py <story_id>` | Actions in a story |
| `list_credentials.py` | `python scripts/read/list_credentials.py` | Credential names/types (no secret values) |
| `list_resources.py` | `python scripts/read/list_resources.py` | Global resources |

### Write Scripts

| Script | Usage | Description |
|---|---|---|
| `import_story.py` | `python scripts/write/import_story.py <file.json> --yes` | Create or update a story. Auto-detects if story exists; shows added/removed actions before writing. |
| `create_resource.py` | `python scripts/write/create_resource.py <name> <value> <type>` | Create resource |
| `update_resource.py` | `python scripts/write/update_resource.py <id> <new_value>` | Update resource value |
| `delete_resource.py` | `python scripts/write/delete_resource.py <id>` | Delete resource (irreversible) |

---

## Skill Reference

| Skill | When to use |
|---|---|
| `/tines-review <story_id>` | Review a story for quality, completeness, and best-practice compliance |
| `/tines-build <description>` | Generate a new story JSON scaffold from a plain-English description |
| `/tines-audit` | Audit the full tenant: unused credentials/resources, misconfigured stories |
| `/tines-session` | View, archive, or restore sessions |

---

## Knowledge Index

When performing a task, read the relevant knowledge files first:

| Task | Read these files |
|---|---|
| Reviewing a story | `knowledge/best_practices.md`, `knowledge/action_types.md` |
| Building a story JSON | `knowledge/story_schema.md`, `knowledge/action_types.md`, `knowledge/connections_and_flow.md` |
| Writing formulas | `knowledge/formulas.md`, `knowledge/formula_functions.md` |
| Auditing credentials/resources | `knowledge/credentials_and_resources.md` |
| Calling the API directly | `knowledge/api_reference.md` |
| Understanding story structure | `knowledge/story_schema.md`, `knowledge/connections_and_flow.md` |
| Building or reviewing AI Agent actions | `knowledge/ai_agents.md`, `knowledge/action_types.md` |

---

## Tines Data Model — Quick Reference

**Story**: A collection of connected actions that automate a workflow. Has one entry point, one or more exit points, and runs when a trigger event arrives.

**Action**: A single step in a story. One of 8 types: Webhook, HTTP Request, Trigger, Event Transform, Send to Story, Receive Email, Send Email, AI Agent. Configured via its `options` object. Connected to other actions via `links`.

**Event**: A JSON object emitted by an action. Flows downstream to connected actions. Contains the action's output (body, headers, code, etc.) plus system metadata.

**Story Run**: One complete execution chain from trigger to terminal actions, initiated by a single incoming event.

**Credential**: An encrypted secret (API key, password, OAuth token). Referenced as `<<CREDENTIAL.name>>`. Never exposed in exports or logs.

**Resource**: A stored configuration value (URL, JSON config, allow list). Referenced as `<<RESOURCE.name>>`. Shared across stories. Not for secrets.

**Team**: Organisational unit. Stories, credentials, and resources belong to a team.

**Formula**: Expression syntax used inside action options to reference upstream data, credentials, resources, and perform transformations. Uses `<<expression>>` syntax.
