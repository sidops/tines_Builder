# API Reference

Base URL: `https://<TINES_TENANT_DOMAIN>/api/v1`
Auth header: `Authorization: Bearer <TINES_API_KEY>`
Content-Type: `application/json`

---

## Pagination

All list endpoints support pagination:

```
GET /api/v1/stories?page=2&per_page=100
```

| Parameter | Default | Max |
|---|---|---|
| `page` | `1` | — |
| `per_page` | `20` | `500` |

**Response `meta` object:**
```json
{
  "meta": {
    "current_page_link": "...",
    "previous_page_link": "...",
    "next_page_link": "...",
    "total_items": 147,
    "total_pages": 2,
    "per_page": 100
  }
}
```

Iterate until `next_page_link` is absent or empty.

---

## Stories

### List Stories
```
GET /api/v1/stories
```
Optional params: `team_id`, `folder_id`, `page`, `per_page`
Response key: `stories`

### Get Story
```
GET /api/v1/stories/{story_id}
```

### Export Story
```
GET /api/v1/stories/{story_id}/export
```
Optional params:
- `randomize_urls` (boolean) — regenerate webhook/page URLs
- `draft_id` (string) — export a specific draft version

Returns the full story JSON (see story_schema.md).

### Import Story
```
POST /api/v1/stories/import
```
Body:
```json
{
  "new_name": "My Story",
  "team_id": 123,
  "data": { ... },
  "folder_id": 456,
  "mode": "new"
}
```
- `mode`: `"new"` (default, always creates) or `"versionReplace"` (update by matching name)

### List Story Run Events
```
GET /api/v1/stories/{story_id}/story-run/{run_id}/events
```

---

## Actions

### List Actions
```
GET /api/v1/actions
```
Optional params: `story_id`, `page`, `per_page`
Response key: `agents`

### Get Action
```
GET /api/v1/actions/{action_id}
```

### Update Action
```
PUT /api/v1/actions/{action_id}
```
Body: partial or full `options` object with updated fields.

### List Action Events
```
GET /api/v1/actions/{action_id}/events
```

### List Action Logs
```
GET /api/v1/actions/{action_id}/logs
```

---

## Global Resources

### List Resources
```
GET /api/v1/global_resources
```
Optional params: `team_id`, `page`, `per_page`
Response key: `global_resources`

### Get Resource
```
GET /api/v1/global_resources/{resource_id}
```

### Create Resource
```
POST /api/v1/global_resources
```
Body:
```json
{
  "name": "api_base_url",
  "value": "https://api.example.com",
  "value_type": "TEXT",
  "team_id": 123
}
```
`value_type` options: `TEXT`, `JWT`, `OAUTH_2`, `AWS`, `HTTP_REQUEST`, `MUTUAL_TLS`, `MULTI_REQUEST`

### Update Resource
```
PUT /api/v1/global_resources/{resource_id}
```
Body:
```json
{ "value": "new value" }
```

Conditional update (only if current value matches):
```json
{
  "value": "new value",
  "if_value": "expected current value"
}
```

Lock/unlock:
```json
{ "locked": true }
```

### Delete Resource
```
DELETE /api/v1/global_resources/{resource_id}
```
Returns 204 on success.

---

## Credentials

### List Credentials
```
GET /api/v1/user_credentials
```
Optional params: `team_id`, `folder_id`, `status` (`UNRESTRICTED`, `RESTRICTED`, `UNUSED_IN_ACTIONS`)
Response key: `user_credentials`

### Get Credential
```
GET /api/v1/user_credentials/{credential_id}
```
Note: the secret value is never returned by any endpoint.

---

## Teams

### List Teams
```
GET /api/v1/teams
```
Response key: `teams`

### Get Team
```
GET /api/v1/teams/{team_id}
```

### List Team Members
```
GET /api/v1/teams/{team_id}/list-members
```

---

## Cases (v2)

### List Cases
```
GET /api/v2/cases
```
Optional params: `assignees`, `tags`, `priority`, `status`, `created_after`, `created_before`, `sla_status`
Response key: `cases`

### Get Case
```
GET /api/v2/cases/{case_id}
```

### Get Case Records
```
GET /api/v2/cases/{case_id}/records
```

---

## Records

### List Records
```
GET /api/v1/records
```
Response key: `records`

### Get Record
```
GET /api/v1/records/{record_id}
```
Optional param: `resolve_artifacts=true` — include full artifact content.

### Create Record
```
POST /api/v1/records
```

### Update Record
```
PUT /api/v1/records/{record_id}
```

---

## Audit Logs

### List Audit Logs
```
GET /api/v1/audit_logs
```
Optional params: `user_id`, `operation_type`, `created_after`, `created_before`
Response key: `audit_logs`

---

## Tenant Info

### Get Tenant Info
```
GET /api/v1/info
```
Returns tenant metadata: domain, name, settings.

---

## HTTP Status Codes

| Code | Meaning |
|---|---|
| `200` | Success (GET, PUT) |
| `201` | Created (POST) |
| `204` | No content (DELETE) |
| `400` | Bad request — check request body |
| `401` | Unauthorized — check API key |
| `403` | Forbidden — insufficient permissions |
| `404` | Not found — check ID |
| `422` | Unprocessable — validation error, check body |
| `429` | Rate limited — back off and retry |
| `500` | Server error |
| `503` | Service unavailable |

---

## Error Response Format

```json
{
  "error": "human readable message",
  "errors": ["field: specific error"]
}
```
