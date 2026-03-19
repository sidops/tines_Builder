# Connections and Event Flow

---

## How Actions Are Wired Together

Actions are connected via the top-level `links` array in the story JSON. Each link defines a directed edge from one action to another.

```json
"links": [
  {
    "source_id": "guid-of-upstream-action",
    "receiver_id": "guid-of-downstream-action"
  }
]
```

- Both values are action **GUIDs** (not names or slugs)
- A single action can have **multiple outgoing links** (fan-out): it emits one event and all connected downstream actions receive it
- A single action can receive from **multiple sources** (fan-in): it processes whichever upstream action emits first
- There is no explicit "connector label" — the connection itself is the relationship

### Trigger Action Branching

When a Trigger action has `emit_no_match: true`, it produces two distinct event streams:
- Matched events → one set of outgoing links
- No-match events → another set of outgoing links

In the `links` array, both are represented as separate link objects with the same `source_id` (the trigger's GUID) but different `receiver_id` values. Tines routes matched vs no-match events to the appropriate downstream actions automatically.

---

## Slug Naming Rule

Every action has a `slug` derived from its `name`. The slug is used to reference the action's output in formulas.

**Derivation rule:**
1. Lowercase the entire name
2. Replace spaces and special characters with underscores
3. Collapse consecutive underscores into one
4. Strip leading/trailing underscores

| Name | Slug |
|---|---|
| `Get Alert Details` | `get_alert_details` |
| `HTTP Request - Enrich IP` | `http_request_enrich_ip` |
| `Trigger: Is High Severity?` | `trigger_is_high_severity` |
| `My Action!!!` | `my_action` |

The slug is what you use in formula references:

```
<<get_alert_details.body.id>>
<<trigger_is_high_severity.rule_matched>>
```

---

## How Data Flows Between Actions

When an action completes, it emits a **JSON event**. Every downstream action (connected via `links`) receives that event and can reference any field from it.

### Referencing Upstream Data

In any `options` field, use `<<slug.field>>` syntax:

```
<<get_alert_details.body.severity>>
<<receive_webhook.headers.x_api_key>>
<<call_enrichment_api.body.results[0].score>>
```

Nested access: use dot notation for objects, `[n]` for array elements.

### The Event Object

Each action receives the full event emitted by its upstream action. The event structure depends on the action type:

**HTTP Request event:**
```json
{
  "body": { ... },
  "headers": { "content-type": "application/json" },
  "code": 200,
  "meta": { "response_time_ms": 142 }
}
```

**Webhook event:**
```json
{
  "body": { ... },
  "headers": { "x_api_key": "..." },
  "method": "POST",
  "query_params": {}
}
```

**Trigger event:**
```json
{
  "rule_matched": true
}
```

**AI Agent event:**
```json
{
  "output": "...",
  "usage": { "input_tokens": 120, "output_tokens": 45 },
  "credits_used": 0.002,
  "duration_ms": 1200
}
```

---

## Entry and Exit Points

### `entry_agent_guid`

The GUID of the action that receives events when the story is called via Send to Story. There can only be one entry agent.

```json
"entry_agent_guid": "uuid-of-first-action"
```

Typically the first Webhook or the first action in the flow.

### `exit_agent_guids`

An array of GUIDs whose output events are returned to the calling story when used as a sub-story.

```json
"exit_agent_guids": ["uuid-of-last-action"]
```

- Required if the story is meant to be called by another story via Send to Story
- Can have multiple exit agents for branching sub-stories
- If not set, Send to Story callers receive no data back

---

## Execution Model

1. A trigger event arrives at an action (webhook, schedule, email, Send to Story call)
2. The action processes its configuration and emits a new event
3. All downstream actions connected via `links` receive the event simultaneously
4. Each downstream action processes and emits its own event
5. This continues until all branches reach actions with no outgoing links
6. The complete chain from initial trigger to final action constitutes one **story run**

### Parallel Execution

When one action links to multiple downstream actions, all of them run **in parallel** — Tines does not guarantee order of execution across parallel branches.

### Fan-in Behaviour

When multiple upstream actions link to the same downstream action, the downstream action runs once for **each** incoming event — it does not wait for or merge events from all upstream actions. If you need to aggregate, use a Send to Story with a loop or an Event Transform in deduplicate mode.

---

## `diagram_layout`

The canvas position of each action, stored as a **stringified JSON** mapping GUIDs to `{x, y}` coordinates.

```json
"diagram_layout": "{\"uuid-1\":{\"x\":100,\"y\":200},\"uuid-2\":{\"x\":400,\"y\":200}}"
```

**Recommended positioning when building:**
- Start at x=100, y=200
- Step right by 300 for each sequential action
- Step down by 200 for each branch
- Increase y by 200 for parallel branches

This keeps the canvas readable when the story is imported into the UI.
