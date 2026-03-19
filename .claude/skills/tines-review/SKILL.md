Review a Tines story for quality, completeness, and best-practice compliance.

Usage: /tines-review <story_id>

Steps:
1. Read `knowledge/best_practices.md` and `knowledge/action_types.md`
2. Run `python scripts/read/export_story.py <story_id>` to export the story to `sessions/current/exports/`
3. Read the exported story JSON
4. Update `sessions/current/session.json` with work_in_progress (type: "review", story_id, story_name, status: "in_progress")
5. Analyse the story against the best practices checklist and produce a structured report
6. Update `sessions/current/context.md` with review findings summary
7. Update `sessions/current/session.json` with work_in_progress status: "complete"

Report structure:

---
## Story Review: <name>

### Overview
- Story ID: <id>
- Action count: <n>
- Entry agent: <name>
- Exit agents: <names>
- Event retention: <keep_events_for in human-readable form>
- Failure monitoring: enabled/disabled

### Action Summary
For each action: name, type, brief description of what it does

### Issues Found
For each issue: severity (Critical / Warning / Suggestion), action name, description, recommended fix

Critical issues (must fix):
- Missing `emit_failure_event` on HTTP Request actions
- Hardcoded secrets (should be CREDENTIAL references)
- No `emit_no_match` on Trigger actions
- `monitor_failures: false`
- No `exit_agent_guids` set (if story may be used as sub-story)

Warnings (should fix):
- Hardcoded URLs or config values (should be RESOURCE references)
- Vague action names (HTTP Request 1, Trigger 2)
- Very short event retention for the story's purpose
- Complex formulas repeated without `local_values`

Suggestions (consider):
- Formula improvements (simpler functions available)
- Structural improvements (unnecessary actions, better organisation)
- Naming consistency

### Quality Score
X/10 — brief justification

### Recommended Next Steps
Ordered list of fixes, numbered so the user can say "apply fix 1" or "apply fixes 2 and 3"
---

## Applying fixes

When the user asks to apply one or more fixes:

1. Work on `sessions/current/exports/<story>.json` (the exported file, not the live tenant)
2. Apply only the requested fixes — do not change anything else
3. Save the result to `sessions/current/exports/<story>_fixed.json`
4. Show a clear change summary to the user before importing:
   - Actions deleted (name, reason)
   - Actions renamed (old name → new name)
   - Config changes (field, old value → new value, how many actions affected)
5. Ask the user to confirm: "Ready to import these changes to the tenant. Shall I proceed?"
6. On confirmation, run: `python scripts/write/import_story.py sessions/current/exports/<story>_fixed.json --yes`
   The script will show the full diff of added/removed action names and confirm the update.
