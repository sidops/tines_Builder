Audit the full Tines tenant for unused resources, misconfigured stories, and hygiene issues.

Usage: /tines-audit

Steps:
1. Read `knowledge/best_practices.md`, `knowledge/credentials_and_resources.md`
2. Update `sessions/current/session.json` with work_in_progress (type: "audit", status: "in_progress")
3. Gather tenant state:
   - `python scripts/read/list_stories.py`
   - `python scripts/read/list_credentials.py`
   - `python scripts/read/list_resources.py`
4. Export all stories: run `python scripts/read/export_story.py <id>` for each story
5. Analyse all exported story JSONs
6. Produce the audit report

Report structure:

---
## Tenant Audit Report
Generated: <timestamp>
Stories analysed: <n>
Credentials checked: <n>
Resources checked: <n>

### Unused Credentials
Credentials not referenced by `<<CREDENTIAL.name>>` in any action options across all stories:
- <name> (ID: <id>, type: <type>) — last updated: <date>

### Unused Resources
Resources not referenced by `<<RESOURCE.name>>` in any action options across all stories:
- <name> (ID: <id>, type: <type>) — last updated: <date>

### Story Issues

For each story with issues:
**<story name>** (ID: <id>)
- [Critical] <issue>
- [Warning] <issue>

Issues to check per story:
- `monitor_failures: false`
- No `exit_agent_guids` set
- HTTP Request actions missing `emit_failure_event`
- Trigger actions missing `emit_no_match`
- Disabled actions with no explanation
- Event retention under 1 hour (may be losing useful debug data)
- `keep_events_for` set to 0 or very large (over 30 days)
- Hardcoded values that should be CREDENTIAL or RESOURCE references

### Disabled Stories
Stories currently disabled but still present in the tenant:
- <name> (ID: <id>) — disabled since: <date if available>

### Summary
- Total critical issues: <n>
- Total warnings: <n>
- Stories with no issues: <n>
- Recommended actions: ordered list
---

7. Update `sessions/current/context.md` with audit summary
8. Update `sessions/current/session.json` with work_in_progress status: "complete"
9. For any remediation actions (deleting unused resources, updating configs), present them as a list and ask the user which ones to proceed with — do not execute writes automatically
