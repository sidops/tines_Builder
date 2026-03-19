# Story Schema

A Tines story export is a single JSON object. This document describes every field.

---

## Top-Level Fields

```json
{
  "schema_version": "18",
  "standard_lib_version": "57",
  "action_runtime_version": "3",

  "name": "Alert Triage",
  "description": "Triages incoming security alerts from SIEM",
  "guid": "a1b2c3d4-e5f6-...",
  "slug": "alert-triage",
  "exported_at": "2026-03-19T14:00:00Z",

  "agents": [...],
  "links": [...],
  "diagram_layout": "{ ... }",

  "send_to_story_enabled": true,
  "entry_agent_guid": "uuid-of-entry-action",
  "exit_agent_guids": ["uuid-of-exit-action"],

  "keep_events_for": 86400,
  "reporting_status": "ENABLED",
  "monitor_failures": true,
  "synchronous_webhooks_enabled": false,

  "tags": ["security", "triage"],
  "forms": [],
  "pages": [],

  "time_saved_value": 10,
  "time_saved_unit": "hours",
  "integration_product": "Elastic SIEM",
  "integration_vendor": "Elastic",
  "origin_story_identifier": ""
}
```

### Field Reference

| Field | Type | Description |
|---|---|---|
| `schema_version` | string | Tines schema version — do not modify |
| `standard_lib_version` | string | Standard library version |
| `action_runtime_version` | string | Action runtime version |
| `name` | string | Display name shown in the UI |
| `description` | string | Human-readable story description |
| `guid` | string | Globally unique identifier for this story |
| `slug` | string | URL-friendly identifier |
| `exported_at` | ISO 8601 | Timestamp of export |
| `agents` | array | All actions in the story (see below) |
| `links` | array | Connections between actions (see below) |
| `diagram_layout` | string | Stringified JSON of canvas positions |
| `send_to_story_enabled` | boolean | Whether this story can be called via Send to Story |
| `entry_agent_guid` | string | GUID of the action that receives incoming events |
| `exit_agent_guids` | array | GUIDs of actions whose output is returned to the caller |
| `keep_events_for` | integer | Event retention in seconds (86400 = 24h) |
| `reporting_status` | string | `ENABLED` or `DISABLED` |
| `monitor_failures` | boolean | Whether failure monitoring is active |
| `synchronous_webhooks_enabled` | boolean | Whether webhooks wait for completion before responding |
| `tags` | array | String tags for organisation |
| `forms` | array | Attached form definitions |
| `pages` | array | Attached page definitions |
| `time_saved_value` | number | Estimated time saved per run |
| `time_saved_unit` | string | Unit for time saved (minutes, hours, days) |
| `integration_product` | string | Primary product this story integrates with |
| `integration_vendor` | string | Vendor of the integrated product |

---

## `agents` Array

Each element represents one action on the canvas.

```json
{
  "type": "HTTPRequestAgent",
  "name": "Get Alert Details",
  "slug": "get_alert_details",
  "guid": "uuid-of-this-action",
  "disabled": false,
  "options": {
    "url": "https://api.example.com/alerts/<<trigger.alert_id>>",
    "method": "GET"
  },
  "reporting": {
    "metrics": {},
    "monitoring": {}
  },
  "customize_event_emitting": {
    "emit_event": true,
    "customize_output": false,
    "meta": {},
    "local_values": []
  }
}
```

### Agent Field Reference

| Field | Type | Description |
|---|---|---|
| `type` | string | Action type (see action_types.md for all values) |
| `name` | string | Display name — becomes the formula slug |
| `slug` | string | Auto-derived from name: lowercase, spaces/specials → underscore |
| `guid` | string | Unique ID used in `links[]` and layout |
| `disabled` | boolean | If true, action is skipped during runs |
| `options` | object | Type-specific configuration (see action_types.md) |
| `reporting.metrics` | object | Metrics configuration |
| `reporting.monitoring` | object | Monitoring configuration |
| `customize_event_emitting.emit_event` | boolean | Whether this action emits an event |
| `customize_event_emitting.customize_output` | boolean | Whether output is customised |
| `customize_event_emitting.meta` | object | Custom output fields |
| `customize_event_emitting.local_values` | array | Pre-computed formula values (see LOCAL key in formulas.md) |

### Action Type Strings

| Display Name | `type` value |
|---|---|
| Webhook | `"WebhookAgent"` |
| HTTP Request | `"HTTPRequestAgent"` |
| Trigger | `"TriggerAgent"` |
| Event Transform | `"EventTransformationAgent"` |
| Send to Story | `"SendToStoryAgent"` |
| Receive Email | `"EmailAgent"` |
| Send Email | `"SendEmailAgent"` |
| AI Agent | `"AIAgent"` |

---

## `links` Array

Defines directed connections between actions.

```json
"links": [
  {
    "source_id": "guid-of-upstream-action",
    "receiver_id": "guid-of-downstream-action"
  }
]
```

- `source_id` — the GUID of the action that emits events
- `receiver_id` — the GUID of the action that receives them
- One action can have multiple outgoing links (fan-out)
- One action can receive from multiple sources (fan-in)
- Trigger actions that have `emit_no_match: true` produce two outgoing links

---

## `diagram_layout`

Stored as a **stringified JSON string** (not a nested object). Maps each agent GUID to its canvas `x`/`y` position.

```json
"diagram_layout": "{\"uuid-action-1\":{\"x\":100,\"y\":200},\"uuid-action-2\":{\"x\":400,\"y\":200}}"
```

When generating a new story, use simple grid positions (e.g. increment x by 300 per column, y by 200 per branch).

---

## What Is and Is Not in an Export

**Included:**
- Full story configuration and metadata
- All action configurations (`options`)
- All connections (`links`)
- Canvas layout
- Tags, pages, forms

**Not included:**
- Event history or run data
- Credential/resource values (only references like `CREDENTIAL.name`)
- Execution logs
- Test data or saved story runs

---

## Key Rules When Building a Story JSON

1. Every action needs a unique `guid` — use UUID v4 format
2. `slug` must match the lowercased, underscore-separated version of `name`
3. `entry_agent_guid` must match the `guid` of the first action
4. `exit_agent_guids` must be set if the story is used with Send to Story
5. Every connection in `links[]` must reference valid action GUIDs
6. `diagram_layout` must include an entry for every action GUID
7. `monitor_failures` should be `true` for production stories
8. `keep_events_for` of `86400` (24h) is a sensible default
