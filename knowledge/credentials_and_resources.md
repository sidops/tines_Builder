# Credentials and Resources

---

## Credentials

Credentials store secrets used by actions at runtime. The secret value is **never** exposed in story exports, logs, or event data — only the reference name travels with the story.

### When to Use a Credential

Use a credential when:
- The value is a secret (API key, password, OAuth token, certificate)
- The value must not appear in event data or exports
- The value needs to be rotated or updated independently of story logic

Do NOT use a resource for secrets. Resources are not encrypted at rest in the same way and their values appear in the API response.

### Credential Types

| Type | `mode` value | Use for |
|---|---|---|
| Text | `"text"` | API keys, tokens, passwords, any plain secret |
| JWT | `"jwt"` | JSON Web Token signing credentials |
| OAuth 2.0 | `"oauth2"` | OAuth flows (client_credentials, auth_code) |
| AWS | `"aws"` | AWS access key + secret key pairs |
| HTTP Request | `"http_request"` | Pre-built authenticated HTTP call |
| Mutual TLS | `"mtls"` | Client certificate + private key pairs |
| Multi Request | `"multi_request"` | Multiple HTTP requests (e.g. refresh then use) |

### Referencing Credentials in Formulas

```
<<CREDENTIAL.api_key>>
<<CREDENTIAL.slack_bot_token>>
<<CREDENTIAL.aws_access>>
```

The credential name must exactly match what was entered when creating it (case-insensitive).

### Example Usage in HTTP Request

```json
{
  "headers": {
    "Authorization": "Bearer <<CREDENTIAL.github_token>>"
  }
}
```

### Security Considerations

1. **Third-party echo risk**: Some APIs return the Authorization header or token in their response body. Use `customize_event_emitting` to strip these fields from emitted events.
2. **Credential access control**: Credentials can be set to `UNRESTRICTED` (any story), `RESTRICTED` (specific stories only), or `UNUSED_IN_ACTIONS`.
3. **Team scope**: Credentials belong to a team. Cross-team sharing is not default.
4. **Rotation**: Updating a credential value in Tines updates it for all stories referencing it immediately — no redeploy needed.

---

## Resources

Resources store non-secret configuration values shared across multiple stories or actions. Think of them as global variables.

### When to Use a Resource

Use a resource when:
- The value may change over time (base URLs, thresholds, allow lists)
- The same value is used in multiple stories
- The value is not sensitive (doesn't need to be hidden from event logs)

### Resource Types

| Type | Use for |
|---|---|
| Text | Simple string values: URLs, identifiers, plain config |
| JSON | Structured config: allow lists, mappings, lookup tables |
| File | Binary or large text files |

### Referencing Resources in Formulas

```
<<RESOURCE.base_api_url>>
<<RESOURCE.approved_domains>>
<<RESOURCE.config>>
```

### Example: Resource as Dynamic Base URL

```json
{
  "url": "<<RESOURCE.api_base_url>>/v2/alerts/<<trigger.body.id>>"
}
```

### Sharing Rules

| Access Level | Who can use it |
|---|---|
| `TEAM` | Only stories in the same team |
| `GLOBAL` | All teams in the tenant |
| `SPECIFIC_TEAMS` | Named teams only |

When a resource with the same name exists on multiple teams, the story uses the resource from its own team.

### Resource Locking

Resources can be locked to prevent accidental changes:
- `locked: true` — the resource value cannot be changed via the UI or API without first unlocking
- Lock/unlock via `PUT /api/v1/global_resources/{id}` with `{"locked": true/false}`
- Useful for production configuration that should not be modified casually

### Change Control and Test Values

When change control is enabled on a tenant, resources can have separate live and test values:
- Live value — used by live story runs
- Test value — used by draft story runs

This lets you test against a staging environment without changing production config.

---

## Choosing Between Credentials and Resources

| Factor | Credential | Resource |
|---|---|---|
| Secret / sensitive | Yes | No |
| Appears in event logs | Never | Can appear |
| Appears in exports | Never | No (only reference) |
| Value visible in API | No | Yes |
| Rotation propagates automatically | Yes | Yes |
| Supports JSON structured data | No (text only) | Yes |
| Supports file storage | No | Yes |
| Example | API key, OAuth token, password | Base URL, config JSON, allow list |

---

## API — Resources

All resource operations use `/api/v1/global_resources`.

**List:**
```
GET /api/v1/global_resources
```

**Get one:**
```
GET /api/v1/global_resources/{id}
```

**Create:**
```
POST /api/v1/global_resources
{
  "name": "api_base_url",
  "value": "https://api.example.com",
  "value_type": "TEXT",
  "team_id": 123
}
```

**Update:**
```
PUT /api/v1/global_resources/{id}
{
  "value": "https://new-api.example.com"
}
```

**Conditional update (only if current value matches):**
```
PUT /api/v1/global_resources/{id}
{
  "value": "new_value",
  "if_value": "expected_current_value"
}
```

**Lock/Unlock:**
```
PUT /api/v1/global_resources/{id}
{
  "locked": true
}
```

**Delete:**
```
DELETE /api/v1/global_resources/{id}
```
