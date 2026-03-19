# Action Types

Tines has 8 action types. Each is configured via the `options` object in the agent definition.
The `type` string used in exported JSON is listed with each action.

---

## 1. Webhook (`WebhookAgent`)

Receives incoming HTTP requests and emits an event for each one. Each webhook gets a
unique URL. The primary trigger mechanism for event-driven stories.

```json
{
  "type": "WebhookAgent",
  "name": "Receive Alert",
  "options": {
    "path": "receive-alert",
    "secret": "my-secret-token",
    "verbs": "post",
    "access_control": "Secret",
    "response": "Ok",
    "response_code": 201,
    "response_headers": {
      "X-Custom-Header": "value"
    },
    "include_headers": true,
    "capture_raw_body": false,
    "match_rules": [
      { "path": "<<body.type>>", "value": "alert", "type": "field==value" }
    ],
    "must_match": 1,
    "rate_limit": {
      "key": "<<headers.x_api_key>>",
      "count": 100,
      "period": 60
    }
  }
}
```

### Field Reference

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `path` | string | yes | — | Plain-text path segment for the webhook URL |
| `secret` | string | no | — | Token appended to URL: `/webhook/<path>/<secret>` |
| `access_control` | string | no | `"Secret"` | `"Public"`, `"Secret"`, `"Team"`, `"Tenant"` |
| `verbs` | string | no | `"post"` | Comma-separated HTTP methods: `get`, `post`, `put`, `patch`, `delete` |
| `response` | string | no | `"Ok"` | Body returned to the caller |
| `response_code` | integer | no | `201` | HTTP status code returned to the caller |
| `response_headers` | object | no | `{}` | Custom headers added to the HTTP response |
| `include_headers` | boolean | no | `true` | Include request headers in the emitted event |
| `capture_raw_body` | boolean | no | `false` | Include the raw unparsed request body in the event |
| `match_rules` | array | no | `[]` | Pre-filter: only emit if rules match (see rule structure below) |
| `must_match` | integer | no | all | Number of `match_rules` that must pass; `1` = any rule (OR logic) |
| `rate_limit.key` | string | no | — | Formula resolving the rate-limit tracking key (e.g. IP, API key) |
| `rate_limit.count` | integer | no | — | Max requests allowed per `period` |
| `rate_limit.period` | integer | no | — | Time window in **seconds**. Exceeding returns HTTP 429. |

### Access Control Values

| Value | Who can call the webhook |
|---|---|
| `"Public"` | Anyone with the URL |
| `"Secret"` | Anyone with the secret token in the URL |
| `"Team"` | Authenticated Tines team members only |
| `"Tenant"` | Authenticated users in the same tenant only |

### Match Rules Structure

```json
"match_rules": [
  {
    "path": "<<body.event_type>>",
    "value": "alert",
    "type": "field==value"
  }
]
```

Rule `type` values: `field==value`, `field!=value`, `regex`, `!regex`, `in`, `not in`

### Webhook URL Format

```
https://<tenant>.tines.com/webhook/<path>/<secret>
```

### Authentication Methods

1. **Secret in URL** — include secret in the path (default)
2. **Authorization header** — Bearer or Basic auth via API key
3. **HMAC-SHA256 signature** — `X-Tines-Signature` header, signed with webhook secret
4. **Access control level** — Team or Tenant restricts to authenticated Tines users

### Emitted Event Fields

```json
{
  "body": { ... },
  "headers": {
    "content_type": "application/json",
    "x_api_key": "abc"
  },
  "method": "POST",
  "query_params": { "page": "2" }
}
```

- Header keys are lowercased and dashes replaced with underscores
- Non-object JSON bodies (arrays, strings, numbers) are wrapped: `{"_json": value}`

### Synchronous Response Mode

When `synchronous_webhooks_enabled: true` on the story, the webhook holds the HTTP
connection open (max 30 seconds) and returns the output of the first exit action as the
response body. Returns HTTP 504 on timeout.

---

## 2. HTTP Request (`HTTPRequestAgent`)

Makes outbound HTTP calls to external APIs and services.

```json
{
  "type": "HTTPRequestAgent",
  "name": "Get Alert Details",
  "options": {
    "url": "<<RESOURCE.api_base_url>>/alerts/<<trigger.body.alert_id>>",
    "method": "GET",
    "headers": {
      "Authorization": "Bearer <<CREDENTIAL.api_key>>",
      "Accept": "application/json"
    },
    "timeout": 30,
    "retries": 3,
    "parse_response_as": "json",
    "emit_failure_event": "on_error_response",
    "log_error_on_status": [400, 401, 403, 404, 500, 503],
    "retry_on_status": [429, 502, 503, 504]
  }
}
```

### Field Reference

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `url` | string | yes | — | Full URL including `https://`. Formula references work here. |
| `method` | string | no | `"post"` | `get`, `post`, `put`, `patch`, `delete` (case-insensitive) |
| `content_type` | string | no | inferred | `json`, `xml`, `form`, `data`, or a full MIME type string |
| `payload` | object | no | `{}` | Request body key-value pairs. Formula references work in values. |
| `query_params` | object | no | `{}` | URL query parameters. Nested arrays use `key[]=v1&key[]=v2` by default. |
| `headers` | object | no | `{}` | Custom HTTP headers |
| `basic_auth` | string | no | — | `"username:password"` |
| `timeout` | integer | no | `30` | Seconds before the request times out |
| `retries` | integer | no | `25` | Max retry attempts. Backoff: 5s → 10min, total ~3h 20min. |
| `retry_on_status` | array | no | `[]` | HTTP codes that trigger automatic retry (e.g. `[429, 503]`) |
| `log_error_on_status` | array | no | `[0, "400-499", "500-599"]` | HTTP codes that trigger error log entries |
| `parse_response_as` | string | no | inferred | `json`, `text`, `xml`, `file` — inferred from Content-Type by default |
| `emit_failure_event` | string | no | `"never"` | `"always"`, `"never"`, `"on_error_response"` |
| `log_error_if` | string | no | — | Formula — log error when this evaluates to TRUE |
| `disable_ssl_verification` | boolean | no | `false` | Skip SSL certificate validation |
| `https_only` | boolean | no | `false` | Reject HTTP redirects |
| `disable_redirect_follow` | boolean | no | `false` | Do not follow HTTP redirects |
| `disable_url_encoding` | boolean | no | `false` | Disable automatic percent-encoding of URL characters |
| `redirect_authorization` | boolean | no | `false` | Preserve Authorization header across hostname redirects |
| `send_get_payload_as_body` | boolean | no | `false` | Send GET request payload in body instead of URL params |
| `use_ntlm_authentication` | boolean | no | `false` | Enable NTLM auth for legacy Windows systems |
| `http_proxy_url` | string | no | — | Route requests through this proxy URL |
| `use_tunnel` | boolean | no | `false` | Route requests through configured Tines Tunnel |
| `custom_certificate_authority_name` | string | no | — | Custom CA for TLS validation |
| `mutual_tls` | object | no | — | mTLS config: `root_certificate`, `client_certificate`, `client_private_key` |

### Content-Type Shorthands

| Shorthand | Full MIME Type |
|---|---|
| `json` | `application/json; charset=utf-8` |
| `xml` | `text/xml; charset=utf-8` |
| `form` | `application/x-www-form-urlencoded` |
| `data` | `multipart/form-data` |

### Pagination

```json
"pagination": {
  "enabled": true,
  "has_more": "<<PAGINATE.previous_response.body.next_page != NULL>>",
  "output_as_single_event": true
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| `pagination.enabled` | boolean | `false` | Activate multi-request pagination |
| `pagination.has_more` | formula | `"PAGINATE.index < 10"` | Condition that evaluates to TRUE while more pages remain |
| `pagination.output_as_single_event` | boolean | `false` | Merge all page responses into one emitted event |

**Pagination variables** available in `url`, `payload`, `query_params`:
- `PAGINATE.index` — current page number (0-based)
- `PAGINATE.previous_response` — full response event from the previous request

**Limits:** max 100 requests per run, 10 MB per page, 100 MB combined total.

### Scheduling

```json
"schedule": [
  { "cron": "0 8 * * *", "timezone": "Europe/Dublin" }
]
```

Runs the action on a cron schedule instead of waiting for an upstream event.

### Emitted Event Fields

```json
{
  "body": { ... },
  "headers": { "content-type": "application/json" },
  "status": 200,
  "meta": { "response_time": 0.142 }
}
```

Note: the status code field is `status` (not `code`).

### mTLS Configuration

```json
"mutual_tls": {
  "root_certificate": "<<CREDENTIAL.mtls_root_ca>>",
  "client_certificate": "<<CREDENTIAL.mtls_client_cert>>",
  "client_private_key": "<<CREDENTIAL.mtls_private_key>>"
}
```

---

## 3. Trigger (`TriggerAgent`)

Tests incoming events against rules to control story flow. The primary branching mechanism.

```json
{
  "type": "TriggerAgent",
  "name": "Is High Severity?",
  "options": {
    "rules": [
      {
        "type": "field==value",
        "path": "<<body.severity>>",
        "value": "high"
      },
      {
        "type": "matches regex",
        "path": "<<body.source_ip>>",
        "value": "^192\\.168\\."
      }
    ],
    "must_match": 1,
    "emit_no_match": true
  }
}
```

### Rule Types

Tines supports **14 rule type comparisons**:

| Rule type string | Description |
|---|---|
| `field==value` | Exact equality |
| `field!=value` | Not equal |
| `is less than` | Numeric less than |
| `is less than or equal to` | Numeric less than or equal |
| `is greater than` | Numeric greater than |
| `is greater than or equal to` | Numeric greater than or equal |
| `matches regex` | Value matches regex pattern |
| `does not match regex` | Value does not match regex |
| `contains` | String contains substring; or array contains exact element |
| `does not contain` | String or array does not contain value |
| `in` | Value is a member of an array |
| `not in` | Value is not a member of an array |
| `is null` | Field is null or absent |
| `is not null` | Field is present and not null |
| `formula is true` | Formula evaluates to TRUE |
| `formula is false` | Formula evaluates to FALSE |

### Field Reference

| Field | Required | Default | Description |
|---|---|---|---|
| `rules` | yes | — | Array of rule objects |
| `rules[].type` | yes | — | Rule type string (see table above) |
| `rules[].path` | yes | — | Reference to the field to test, using `<<field.path>>` syntax |
| `rules[].value` | yes | — | Value to compare against. Can be a string, number, array, or formula. |
| `must_match` | no | all rules | `1` = any single rule passes (OR logic); default = all rules must pass (AND logic) |
| `emit_no_match` | no | `false` | Emit a separate event when no rules match — **always enable this** |
| `customize_output` | no | — | Control the structure of the emitted event |
| `local_values` | no | — | Pre-compute values for use via `LOCAL.name` in rules |
| `emit_failure_event` | no | `"never"` | `"always"`, `"never"`, `"on_error_response"` |
| `log_error_if` | no | — | Formula — log error when this evaluates to TRUE |

### Path Reference Syntax

Trigger rules use `<<field.path>>` syntax (not `{{.field}}` which is invalid):

```json
{ "path": "<<body.severity>>", "value": "high", "type": "field==value" }
{ "path": "<<get_alert.body.source_ip>>", "value": "^10\\.", "type": "matches regex" }
{ "path": "<<body.count>>", "value": "0", "type": "is greater than" }
```

Reference upstream action output by slug: `<<action_slug.body.field>>`

### Emitted Events

- **Match**: `{ "rule_matched": true }`
- **No match** (when `emit_no_match: true`): `{ "rule_matched": false }`

### if/else Pattern

```
Trigger (emit_no_match: true)
  ├── [matched] ──→ Positive branch actions
  └── [no match] ──→ Negative branch actions
```

Create two outgoing links from the trigger in `links[]` — one to each branch. Tines routes
matched vs no-match events to the correct downstream actions automatically.

---

## 4. Event Transform (`EventTransformationAgent`)

Manipulates events or controls workflow behaviour. Operates in one of 8 modes.

> **Note:** Tenants created after **January 8, 2025** have a 10-minute execution limit per Event Transform action.

### Mode Overview

| Mode | Description |
|---|---|
| `automatic` | Pass event through, optionally reshaping the output |
| `message` | Emit a custom message/value, discarding the incoming event |
| `extract` | Pick specific fields and emit them as a new event |
| `explode` | Emit one separate event per element in an array |
| `implode` | Collect multiple events and combine into one |
| `deduplicate` | Suppress duplicate events within a time window |
| `delay` | Hold the event for a set duration before emitting |
| `throttle` | Rate-limit event emission |

### Mode: `automatic`

Passes the event through unchanged, or with custom output defined.

```json
{
  "mode": "automatic",
  "include_metadata": false
}
```

Use `customize_event_emitting` at the agent level to reshape output in this mode.

### Mode: `message`

Emits a custom value — discards the incoming event entirely.

```json
{
  "mode": "message",
  "message": "<<get_data.body.result>>"
}
```

The `message` field can be any formula expression. Output event: `{ "message": <result> }`

Also the required output mode for stories acting as Send-to-Story sub-stories — the exit action must use `message` mode to return data to the caller.

### Mode: `extract`

Picks specific fields from the incoming event and emits them as a new flat event.

```json
{
  "mode": "extract",
  "extract": [
    { "name": "alert_id", "path": "<<body.id>>" },
    { "name": "severity", "path": "<<body.attributes.severity>>" },
    { "name": "source_ip", "path": "<<body.network.src_ip>>" }
  ]
}
```

Each item in `extract`:
- `name` — key in the output event
- `path` — formula expression resolving to the value

### Mode: `explode`

Emits one separate event per element in an array — fan-out pattern.

```json
{
  "mode": "explode",
  "path": "<<get_alerts.body.alerts>>",
  "to": "alert"
}
```

- `path` — formula resolving to the array to explode
- `to` — key name used in each emitted event: `{ "alert": <element> }`

Each downstream action receives one event per array element. Useful for parallel processing
without loops.

### Mode: `implode`

Collects multiple incoming events and combines them into a single event. Inverse of explode.

```json
{
  "mode": "implode",
  "size_path": "<<body.total>>",
  "guid_path": "<<body.run_id>>"
}
```

- `size_path` — formula resolving to the expected total count of events to collect
- `guid_path` — formula resolving to a grouping key (all events with the same key are grouped)

### Mode: `deduplicate`

Suppresses events that share the same value of a key within a time window.

```json
{
  "mode": "deduplicate",
  "path": "<<body.alert_id>>",
  "lookback": 3600
}
```

- `path` — formula resolving to the deduplication key
- `lookback` — time window in **seconds** to check for duplicates

Events with a key already seen within `lookback` seconds are silently dropped.

### Mode: `delay`

Holds the event for a set period before emitting it downstream.

```json
{
  "mode": "delay",
  "seconds": 300
}
```

- `seconds` — number of seconds to hold the event

### Mode: `throttle`

Rate-limits event emission.

```json
{
  "mode": "throttle",
  "key": "<<body.tenant_id>>",
  "count": 10,
  "period": 60
}
```

- `key` — formula resolving to the throttle tracking key
- `count` — max events allowed per `period`
- `period` — time window in seconds

### Common Fields (all modes)

| Field | Description |
|---|---|
| `rules` | Array of match criteria — only execute if rules pass |
| `must_match` | Number of rules that must pass |
| `include_metadata` | Add `meta` key with execution details to emitted event |

---

## 5. Send to Story (`SendToStoryAgent`)

Invokes another Tines story as a sub-routine. The calling story waits for the sub-story
to complete and receives its output.

```json
{
  "type": "SendToStoryAgent",
  "name": "Enrich IP Address",
  "options": {
    "story": "<<STORY.ip_enrichment>>",
    "payload": {
      "ip": "<<trigger.body.source_ip>>",
      "context": "<<trigger.body.alert_id>>"
    },
    "send_payload_as_body": true,
    "send_to_draft": false
  }
}
```

### Field Reference

| Field | Required | Default | Description |
|---|---|---|---|
| `story` | yes | — | Story reference: `<<STORY.story_name>>` or a numeric story ID |
| `payload` | yes* | — | Data sent to the sub-story. Required unless the sub-story defines named inputs. |
| `send_payload_as_body` | no | `true` | When `true`, payload is nested under `body` in the entry event. When `false`, sent as-is. |
| `send_to_draft` | no | `false` | Send to the draft version of the sub-story (requires change control to be enabled) |
| `loop` | no | — | Formula resolving to an array — iterates the sub-story call over each element |

### Story Reference

Use the formula `<<STORY.story_name>>` where `story_name` is the story's name in snake_case.
Tines looks up the story by name in the same team first, then globally.

You can also use a numeric story ID directly:
```json
{ "story": 42 }
```

### Loop Processing

```json
{
  "story": "<<STORY.enrich_indicator>>",
  "loop": "<<get_indicators.body.iocs>>",
  "payload": {
    "indicator": "<<LOOP.value>>",
    "index": "<<LOOP.index>>"
  }
}
```

**Loop variables:**
- `<<LOOP.value>>` — current array element (object, string, or number)
- `<<LOOP.index>>` — current position, 0-based

**Limits:**
- Maximum **20,000 elements** per loop
- For larger arrays, chunk first: `CHUNK_ARRAY(array, 1000)`
- A single failure in the loop stops all remaining iterations
- Output is a single aggregated event containing all results as a list

### Sub-story Requirements

For a story to be called via Send to Story it must have:
1. A **Webhook** action as the entry action (set as `entry_agent_guid`)
2. An **Event Transform in `message` mode** as the exit action (set in `exit_agent_guids`)
3. `send_to_story_enabled: true` at the story level

The `message` mode Event Transform is what returns data back to the caller.

### Entry Action Metadata

When a sub-story is invoked, its entry action event automatically includes a `meta` key:

```json
{
  "body": { ... },
  "meta": {
    "event_id": "...",
    "action_id": "...",
    "story_id": "...",
    "team_id": "...",
    "story_run_guid": "...",
    "draft_id": null,
    "group_id": null
  }
}
```

### Accessing Sub-story Output

In the calling story, the output of the Send to Story action is the value returned by the
sub-story's `message` mode exit action:

```
<<enrich_ip_address.message>>
<<enrich_ip_address.body.reputation>>
```

---

## 6. Receive Email (`EmailAgent`)

Emits an event when an email arrives. Supports two modes: a Tines-hosted email address
or polling an existing IMAP mailbox.

### Mode: Email (Default)

Tines generates a unique email address. Emit events when messages arrive at it.

```json
{
  "type": "EmailAgent",
  "name": "Receive Phishing Report",
  "options": {
    "mode": "email"
  }
}
```

The generated email address is visible in the action's settings in the UI. Users or
systems forward or send emails directly to this address.

### Mode: IMAP

Poll an existing IMAP mailbox for new emails.

```json
{
  "type": "EmailAgent",
  "name": "Poll Support Inbox",
  "options": {
    "mode": "imap",
    "host": "imap.example.com",
    "port": 993,
    "ssl": true,
    "username": "<<CREDENTIAL.email_user>>",
    "password": "<<CREDENTIAL.email_password>>",
    "folder": "INBOX",
    "mark_as_read": true,
    "delete_after_read": false
  }
}
```

### IMAP Field Reference

| Field | Required | Default | Description |
|---|---|---|---|
| `mode` | yes | `"email"` | `"email"` or `"imap"` |
| `host` | yes (imap) | — | IMAP server hostname |
| `port` | no | `993` | IMAP port |
| `ssl` | no | `true` | Use SSL/TLS |
| `username` | yes (imap) | — | Email account username — use `<<CREDENTIAL.name>>` |
| `password` | yes (imap) | — | Email account password — use `<<CREDENTIAL.name>>` |
| `folder` | no | `"INBOX"` | Mailbox folder to poll |
| `mark_as_read` | no | `true` | Mark processed emails as read |
| `delete_after_read` | no | `false` | Delete emails after processing |

### Emitted Event Fields

```json
{
  "from": "sender@example.com",
  "to": "tines-address@tines.io",
  "subject": "Suspicious email report",
  "body": "Plain text body...",
  "html_body": "<p>HTML body...</p>",
  "date": "2026-03-19T14:30:00Z",
  "attachments": [
    {
      "filename": "malware.eml",
      "content_type": "message/rfc822",
      "base64encodedcontents": "..."
    }
  ]
}
```

### Common Use Cases
- Receive phishing reports forwarded from users
- Trigger workflows on incoming support emails
- Process email-based alerts from monitoring systems

---

## 7. Send Email (`SendEmailAgent`)

Sends an email to one or more recipients. All emails originate from `mail@tines.io`.

```json
{
  "type": "SendEmailAgent",
  "name": "Notify Analyst",
  "options": {
    "recipients": "analyst@example.com",
    "sender_name": "Tines Security Bot",
    "subject": "New Alert: <<trigger.body.alert_name>>",
    "body": "<h2>Alert Details</h2><p>Severity: <<trigger.body.severity>></p><p><<trigger.body.description>></p>",
    "content_type": "text/html",
    "reply_to": "security@example.com",
    "cc": "team-lead@example.com",
    "attachments": [
      {
        "filename": "report.json",
        "base64encodedcontents": "<<BASE64_ENCODE(JSON_STRINGIFY(trigger.body))>>",
        "content_type": "application/json"
      }
    ]
  }
}
```

### Field Reference

| Field | Required | Default | Description |
|---|---|---|---|
| `recipients` | yes | — | Recipient address(es) — string or array of strings |
| `subject` | yes | — | Email subject. Formula references work here. |
| `body` | no | — | Email body. Supports HTML and formula references. |
| `content_type` | no | inferred | `"text/plain"` or `"text/html"` |
| `sender_name` | no | — | Display name shown to recipient: `"Alice <mail@tines.io>"` |
| `reply_to` | no | — | Reply-to address — replies go here instead of `mail@tines.io` |
| `cc` | no | — | CC recipient(s) — string or array |
| `bcc` | no | — | BCC recipient(s) — string or array |
| `attachments` | no | `[]` | Array of attachment objects (see below) |
| `capture_rfc822` | no | `false` | Include delivered message in RFC 822 format in emitted event |

### Attachment Structure

```json
{
  "filename": "evidence.pdf",
  "base64encodedcontents": "<<BASE64_ENCODE(get_report.body.file_data)>>",
  "content_type": "application/pdf"
}
```

| Field | Description |
|---|---|
| `filename` | Name of the file as it appears to the recipient |
| `base64encodedcontents` | Base64-encoded file content |
| `content_type` | MIME type of the file |

### Emitted Event Fields

```json
{
  "status": "success",
  "mail": {
    "recipients": ["analyst@example.com"],
    "subject": "New Alert: Brute Force Detected",
    "body": "...",
    "attachments": [{ "filename": "report.json" }]
  }
}
```

### Limits

- **Community Edition**: 200 emails per day
- HTML body is automatically sanitised and wrapped in `<html><body>` tags if not present

---

## 8. AI Agent (`AIAgent`)

Runs an LLM prompt or hosts an interactive chat interface. Two modes: `task` (automated) and `chat` (interactive).

> **Full reference**: See `knowledge/ai_agents.md` for complete field documentation, tool types, output schema, agentic loop behaviour, credits, vision, and prompting patterns.

```json
{
  "type": "AIAgent",
  "name": "Classify Alert",
  "options": {
    "mode": "task",
    "model": "eu.anthropic.claude-3-7-sonnet-20250219",
    "prompt": "Classify the following alert: <<trigger.body.description>>",
    "system_instructions": "You are a security analyst. Respond with JSON only.",
    "output_schema": {
      "type": "object",
      "properties": {
        "classification": { "type": "string", "enum": ["true_positive", "false_positive"] },
        "confidence": { "type": "number" }
      },
      "required": ["classification", "confidence"]
    },
    "temperature": 0.2,
    "timeout": 60,
    "retries": 3,
    "tools": [
      { "type": "think" },
      { "type": "send_to_story", "name": "EnrichIP", "timeout_seconds": 30 }
    ]
  }
}
```

### Key Fields (Task Mode)

| Field | Required | Default | Description |
|---|---|---|---|
| `mode` | yes | — | `"task"` or `"chat"` |
| `model` | no | smart | Exact model ID — always pin for production |
| `prompt` | yes (task) | — | Input instruction and data; formula references work here |
| `system_instructions` | no | — | Role, output format, constraints |
| `output_schema` | no | — | JSON Schema — forces structured output; `output` field becomes a parsed object |
| `temperature` | no | `0.2` | 0 = deterministic; use 0–0.3 for structured tasks |
| `timeout` | no | `30` | Seconds per LLM request |
| `retries` | no | `25` | Max retry attempts |
| `image` | no | — | Base64 image or array — Claude models only |
| `tools` | no | `[]` | Array of tool objects: `think`, `code_analysis`, `send_to_story`, `mcp`, `function` |

### Tool Types (summary)

| Type | Description |
|---|---|
| `think` | Internal reasoning scratchpad — no external calls |
| `code_analysis` | Write and execute Python code |
| `send_to_story` | Invoke another Tines story as a function |
| `mcp` | Call a remote MCP server via HTTP/SSE |
| `function` | Custom tool with JSON Schema parameter definition |

### Emitted Event Fields

**Without tools:**
- `output` — string response (or parsed JSON object if `output_schema` is set)
- `metadata.input_tokens`, `metadata.output_tokens`
- `metadata.credits_used`, `metadata.remaining_credits`
- `metadata.model`, `metadata.duration`

**With tools (agentic):**
- `output` — final response
- `steps[]` — array of agent/tool turns showing the full reasoning trail
  - `steps[n].role` — `"agent"` or `"tool"`
  - `steps[n].tool_name` — tool called (tool steps only)
  - `steps[n].inputs` — parameters the AI passed to the tool
  - `steps[n].output` — tool result returned to the AI
- `metadata` — same fields as above

### Chat Mode Key Fields

| Field | Required | Description |
|---|---|---|
| `url_identifier` | yes | URL slug: `https://<tenant>.tines.com/chat/<slug>` |
| `system_instructions` | yes | Role, scope, success criteria |
| `initial_message` | no | Opening message shown to user |
| `idle_timeout_minutes` | no | Auto-end after inactivity |
| `access_control` | no | `{"type": "public"}` or `{"type": "restricted", "allowed_users": [...]}` |
| `appearance` | no | `{"action_color": "#hex", "page_logo": "url", "theme": "light\|dark"}` |

Chat supports file attachments from users: PNG, JPEG, GIF, WEBP, PDF, CSV, TXT, DOC, DOCX, XLS, XLSX (max 3 files, 4.5 MB each).

---

## Action Type String Reference

| Display Name | `type` value in JSON |
|---|---|
| Webhook | `WebhookAgent` |
| HTTP Request | `HTTPRequestAgent` |
| Trigger | `TriggerAgent` |
| Event Transform | `EventTransformationAgent` |
| Send to Story | `SendToStoryAgent` |
| Receive Email | `EmailAgent` |
| Send Email | `SendEmailAgent` |
| AI Agent | `AIAgent` |
