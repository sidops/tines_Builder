# Best Practices

Patterns and anti-patterns for building high-quality Tines stories.

---

## Naming

**Actions:**
- Use clear, verb-noun names: `Get Alert Details`, `Enrich IP Address`, `Notify Analyst`
- The name becomes the formula slug — it is used everywhere downstream to reference data
- Avoid vague names like `HTTP Request 1` or `Trigger 2`
- Avoid special characters beyond hyphens and colons — they become underscores in slugs

**Stories:**
- Name stories by their mission: `Alert Triage`, `User Offboarding`, `IP Enrichment`
- Sub-stories (called via Send to Story) should be named as utilities: `Enrich IP`, `Create Jira Ticket`

**Credentials:**
- Include the service name: `slack_bot_token`, `github_api_key`, `elastic_api_key`
- Lowercase with underscores — matches formula reference syntax

**Resources:**
- Include the purpose: `elastic_base_url`, `approved_sender_list`, `severity_thresholds`

---

## Error Handling

### Always Set `emit_failure_event` on HTTP Request Actions

```json
"emit_failure_event": "on_error_response"
```

Options:
- `"never"` — failure is silently dropped (bad for production)
- `"always"` — always emit, even on success (useful for debugging)
- `"on_error_response"` — emit only when HTTP code >= 400 (recommended)

Without this, a failed API call produces no event and the story silently stops.

### Route Failure Events

Every HTTP Request action with `emit_failure_event` set should have a downstream Trigger or action on its failure path:

```
HTTP Request → [success] → Next Step
            → [failure] → Log Error / Send Alert / Create Case
```

### Use `log_error_on_status`

```json
"log_error_on_status": [400, 401, 403, 404, 500, 503]
```

This creates actionable error logs even when the story continues.

### Implement Retries for Transient Failures

```json
"retry_on_status": [429, 502, 503, 504]
```

For rate-limited or temporarily unavailable APIs.

### Use `IF_ERROR` for Formula Safety

```
<<IF_ERROR(action.body.nested.field, "default_value")>>
```

Prevents formula errors from halting execution when a field might not exist.

---

## Branching (if/else)

### Always Enable `emit_no_match` on Trigger Actions

If a Trigger action has `emit_no_match: false` (the default), events that don't match simply disappear. This makes debugging very hard.

```json
"emit_no_match": true
```

Then connect the no-match path to at least a logging action or a dead-end note.

### Pattern: if/else Branch

```
                    ┌─[matched]──→ Take Action
Trigger (rules) ────┤
                    └─[no match]─→ Log / Skip / Alternate Action
```

### Pattern: Multi-way Branch

Use multiple chained Trigger actions for more than two branches:
```
Trigger: Is Critical? ──[match]──→ P1 Handler
         └─[no match]──→ Trigger: Is High? ──[match]──→ P2 Handler
                          └─[no match]──→ P3 Handler
```

---

## Loops

### Use Send to Story for Array Processing

Send to Story with `loop` is the standard pattern for processing arrays:

```json
{
  "story": "<<STORY.process_item>>",
  "loop": "<<get_results.body.items>>",
  "payload": {
    "item": "<<LOOP.value>>"
  }
}
```

### Loop Limits

- Maximum **20,000 elements** per loop
- If your array may exceed this, chunk it first using `CHUNK_ARRAY`
- Use `serial` loop mode when processing order matters

### Avoid Inline Loops

Do not use `<for>` tags in large HTTP Request payloads — use Send to Story loops instead. Tag-based loops are for formatting output text, not for driving execution flow.

---

## Send to Story vs Inline Actions

| Use Send to Story | Use Inline Actions |
|---|---|
| Logic is reused in 2+ stories | Logic is only needed in this one story |
| Processing a sub-routine with a clear input/output contract | Simple one-off transformation |
| You want to version and test the sub-routine independently | You want to keep the story self-contained |
| Array processing (loop) | Single-item processing |

### Sub-story Requirements

A story intended to be called via Send to Story must have:
- `send_to_story_enabled: true`
- `entry_agent_guid` set to the first action's GUID
- `exit_agent_guids` set to the final action(s) GUID — otherwise the caller receives no data

---

## `local_values` for Complex Formulas

When an action uses the same complex formula in multiple fields, define it once in `local_values`:

```json
"customize_event_emitting": {
  "local_values": [
    {
      "name": "clean_ip",
      "value": "<<TRIM(DOWNCASE(trigger.body.source_ip))>>"
    }
  ]
}
```

Then reference it anywhere in the action's options:
```
<<LOCAL.clean_ip>>
```

Benefits: easier to read, single point of change, computed once.

---

## Production Hygiene

### Always Enable `monitor_failures`

```json
"monitor_failures": true
```

Without this, story failures are invisible. Set to `true` on every production story.

### Set Appropriate `keep_events_for`

| Volume | Retention |
|---|---|
| Low volume (< 100 events/day) | `604800` (7 days) |
| Medium volume | `86400` (24 hours, default) |
| High volume (> 10k events/day) | `3600` (1 hour) |

Excessively long retention on high-volume stories increases storage usage.

### Remove Disabled Actions

Disabled actions left in a story are confusing. If an action is no longer needed:
1. Delete it entirely
2. Or leave a Note action explaining why it's disabled

### Define Exit Agents

Even if a story is not currently used as a sub-story, define `exit_agent_guids`. It makes the story reusable without needing to edit it later.

### Use Resources for Values That Change

Any value that might need to be updated without editing the story should be a resource:
- Base API URLs
- Feature flag thresholds
- Allow/block lists
- Configuration objects

---

## Credential and Resource References

- Always use `<<CREDENTIAL.name>>` for secrets — never hardcode
- Use `<<RESOURCE.name>>` for any value referenced in multiple stories
- If a value is used only once in only one story, an inline value is acceptable
- Protect production resources with `locked: true`

---

## Reviewing a Story — Checklist

When reviewing a story with `/tines-review`, check each of these:

- [ ] All HTTP Request actions have `emit_failure_event` set to `on_error_response` or `always`
- [ ] All Trigger actions have `emit_no_match: true`
- [ ] Failure event paths connect to a meaningful action (not just dead ends)
- [ ] No hardcoded secrets — all secrets use `CREDENTIAL` references
- [ ] No hardcoded URLs or config values that should be `RESOURCE` references
- [ ] Action names are descriptive (no `HTTP Request 1`, `Trigger 2`)
- [ ] `monitor_failures: true` is set
- [ ] `exit_agent_guids` is populated
- [ ] `keep_events_for` is set appropriately for the story's volume
- [ ] Disabled actions are explained or removed
- [ ] Loops are under 20,000 elements in realistic scenarios
- [ ] Complex formulas repeated across multiple fields use `local_values`
