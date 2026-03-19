# AI Agents in Tines

The AI Agent action (`AIAgent`) integrates LLMs into stories for autonomous task execution,
structured data analysis, and interactive chat interfaces. This file is the primary reference
for building and reviewing AI agent actions.

---

## Two Modes

| Mode | `mode` value | Use for |
|---|---|---|
| Task | `"task"` | One-shot prompt → response; agentic tool-calling loops; automated reasoning |
| Chat | `"chat"` | Interactive chat interface for end users; requester workflows |

---

## Available Models

Models are specified via the `model` field. If omitted, Tines uses the default "smart" model.

### Anthropic Claude (confirmed supported)

| Model ID | Notes |
|---|---|
| `eu.anthropic.claude-3-7-sonnet-20250219` | EU-hosted Claude 3.7 Sonnet — recommended for most tasks |
| `anthropic.claude-3-7-sonnet-20250219` | US-hosted variant |

**Claude models are the only confirmed models for vision (image) input.**

Regional prefix `eu.` routes data through EU infrastructure — important for GDPR compliance.

### Other Families

OpenAI, Google, and other model families are listed in Tines settings but exact model ID strings were not confirmed in the docs. Use the Tines UI model selector to see the full current list, then note the exact model ID string for use in JSON config.

### Default Model

Omitting the `model` field uses Tines' "smart" default, which Tines may update over time. For production stories, always pin a specific model to avoid unexpected behaviour changes.

---

## Task Mode — Full Configuration

```json
{
  "type": "Agents::LLMAgent",
  "name": "Classify Alert",
  "options": {
    "mode": "task",
    "model_id": "eu.anthropic.claude-3-7-sonnet-20250219",
    "prompt": "Classify the following security alert as true_positive or false_positive.\n\nAlert: <<trigger.body.alert_description>>\nSource IP: <<trigger.body.source_ip>>\nSeverity: <<trigger.body.severity>>",
    "instructions": "You are a security analyst. Respond with JSON only. Do not include explanation outside the JSON object.",
    "output_structure": {
      "type": "object",
      "properties": {
        "classification": {
          "type": "string",
          "enum": ["true_positive", "false_positive", "needs_review"]
        },
        "confidence": {
          "type": "number",
          "description": "Confidence score 0.0–1.0"
        },
        "reasoning": {
          "type": "string"
        }
      },
      "required": ["classification", "confidence", "reasoning"]
    },
    "emit_failure_event": true
  }
}
```

> **Important — confirmed field names (verified against live tenant):**
> - Action type is `Agents::LLMAgent` (not `AIAgent`)
> - `model_id` + `provider_id` (not `model`) — use `model_id` with the exact model string (e.g. `"eu.anthropic.claude-3-7-sonnet-20250219"`) and `provider_id` with your tenant's Anthropic provider integer ID (find it in your Tines AI settings)
> - `instructions` (not `system_instructions`)
> - `output_structure` (not `output_schema`)
> - `tools` is a **top-level field** on the agent object, not inside `options`
> - `emit_failure_event` goes inside `options`

### Task Mode Field Reference

| Field | Location | Required | Description |
|---|---|---|---|
| `mode` | options | yes | Must be `"task"` |
| `prompt` | options | yes | The user-facing instruction and data. Formula references work here. |
| `model_id` | options | yes | Exact model ID string — pin for production (e.g. `"eu.anthropic.claude-3-7-sonnet-20250219"`). |
| `provider_id` | options | yes | Provider integer ID for the AI provider. Find this in your Tines tenant's AI settings. |
| `instructions` | options | no | System-level rules, role definition, output format constraints |
| `output_structure` | options | no | JSON Schema the response must conform to |
| `timeout` | options | no | Seconds per LLM request (e.g. `300` for complex tasks) |
| `emit_failure_event` | options | no | Set `true` — without this, AI failures silently drop the event |
| `code_analyst_enabled` | options | no | Set `false` to disable code execution tool |
| `tools` | top-level | no | Array of tool objects — sits on the agent, NOT inside options |

---

## Chat Mode — Full Configuration

Chat mode exposes the AI as an interactive chat interface accessible via URL.

```json
{
  "type": "Agents::LLMAgent",
  "name": "Support Bot",
  "options": {
    "mode": "chat",
    "model": "eu.anthropic.claude-3-7-sonnet-20250219",
    "url_identifier": "support-bot",
    "system_instructions": "You are a customer support agent. Help users resolve technical issues. If you cannot resolve the issue, use the create_ticket tool to escalate. You are successful when the user confirms their issue is resolved or a ticket has been created.",
    "initial_message": "Hi! How can I help you today?",
    "idle_timeout_minutes": 30,
    "access_control": {
      "type": "restricted",
      "allowed_users": ["support@example.com"]
    },
    "appearance": {
      "action_color": "#FF4757",
      "page_logo": "https://example.com/logo.png",
      "theme": "light"
    },
    "tools": [
      {
        "type": "send_to_story",
        "name": "CreateSupportTicket",
        "timeout_seconds": 120
      }
    ]
  }
}
```

### Chat Mode Field Reference

| Field | Type | Required | Description |
|---|---|---|---|
| `mode` | string | yes | Must be `"chat"` |
| `url_identifier` | string | yes | URL slug for the chat page: `https://<tenant>.tines.com/chat/<url_identifier>` |
| `system_instructions` | string | yes | Role definition, task scope, and success criteria. Include when to use tools. |
| `model` | string | no | Exact model ID string |
| `initial_message` | string | no | First message shown to user when chat opens |
| `idle_timeout_minutes` | integer | no | Minutes of inactivity before chat ends. Timer resets on user typing. |
| `access_control` | object | no | Who can access the chat (see below) |
| `appearance` | object | no | UI colours and logo |
| `tools` | array | no | Tools the AI can invoke during the conversation |

### Access Control

```json
"access_control": {
  "type": "public",      // Anyone with the URL can access
}

"access_control": {
  "type": "restricted",
  "allowed_users": ["user@example.com", "team@example.com"]
}
```

### Appearance

```json
"appearance": {
  "action_color": "#0066CC",    // Hex colour for buttons and highlights
  "page_logo": "https://...",   // URL to logo image
  "theme": "light"              // "light" or "dark"
}
```

### Chat File Attachments

Users can attach files in chat mode:

| Format | Types |
|---|---|
| Images | PNG, JPEG, GIF, WEBP |
| Documents | PDF, CSV, MD, TXT, DOC, DOCX, XLS, XLSX |

Limits:
- Max **3 files** per message
- Max **4.5 MB** per file

### Conversation Behaviour

- Conversation history is maintained across the entire session
- System instructions persist throughout — the AI always knows its role
- Chat ends when: system-instructed goal is achieved, user closes, idle timeout exceeded
- The AI can reference earlier messages in the conversation

---

## Tools / Function Calling

Tools give the AI the ability to take actions during its reasoning loop. After calling a tool, the AI receives the result and decides whether to call another tool or produce a final answer.

### Tool Types

#### 1. `send_to_story` — Call Another Story

Invoke a Tines story as a function. The story's exit action output is returned to the AI.

```json
{
  "type": "send_to_story",
  "name": "EnrichIPAddress",
  "timeout_seconds": 60
}
```

| Field | Required | Description |
|---|---|---|
| `type` | yes | `"send_to_story"` |
| `name` | yes | Exact name of the story to invoke |
| `timeout_seconds` | no | How long to wait for the story to complete |

The AI decides when to call this tool and what payload to send based on its reasoning. The payload is derived from the AI's context.

#### 2. `think` — Internal Reasoning Scratchpad

Allows the AI to reason through a complex problem before responding. Does not call any external system — purely internal.

```json
{
  "type": "think"
}
```

Use when: the task involves multi-step reasoning, decision trees, or planning before acting.

#### 3. `code_analysis` — Write and Execute Code

Allows the AI to write and execute code (Python) for data analysis, calculations, or transformation.

```json
{
  "type": "code_analysis"
}
```

Use when: the task involves mathematical analysis, CSV/data processing, or any computation better done in code than natural language.

#### 4. `GroupAgent` — Embedded Custom Tool (preferred over `send_to_story`)

A `GroupAgent` is a self-contained mini-story embedded directly inside the LLMAgent's `tools[]` array. It is the **preferred way to give an AI agent access to external APIs** — it keeps everything in one story, avoids cross-story dependencies, and gives the AI direct control over tool inputs.

**When to use GroupAgent instead of `send_to_story`:**
- The tool wraps a single API call or a short sequence of calls
- You don't need the tool to be reused by other stories independently
- You want the AI agent to control the exact inputs (parameters defined explicitly)
- You're building an orchestrator that replaces a multi-action chain

**Top-level structure:**

```json
{
  "type": "Agents::LLMAgent",
  "name": "My Orchestrator",
  "tools": [
    {
      "type": "Agents::GroupAgent",
      "name": "ToolName",
      "description": "One sentence: what this tool does and when the AI should call it. Be specific — this is what the AI reads to decide when to use it.",
      "options": {
        "input_param_slug": ""
      },
      "group": {
        "agents": [ ... ],
        "links": [ ... ],
        "diagram_layout": "{}"
      }
    }
  ],
  "options": { ... }
}
```

> **Critical:** `tools` is a **top-level field on the agent**, NOT inside `options`. Placing it in `options` causes it to be silently ignored.

**Internal agent order (always follow this):**

| Index | Type | Purpose |
|---|---|---|
| 0 | `Agents::GroupInputAgent` | Declares the input parameters the AI must provide |
| 1 | `Agents::GroupOutputAgent` | Declares what the tool returns to the AI |
| 2+ | Any Tines action | The actual work (HTTP requests, transforms, etc.) |

**GroupInputAgent — defining parameters:**

```json
{
  "type": "Agents::GroupInputAgent",
  "name": "Input",
  "options": {
    "options": [
      {
        "name": "Channel ID",
        "slug": "channel_id",
        "type": "TEXT",
        "required": true
      },
      {
        "name": "Message",
        "slug": "message",
        "type": "TEXT",
        "required": false
      }
    ]
  }
}
```

**GroupOutputAgent — defining the return value:**

```json
{
  "type": "Agents::GroupOutputAgent",
  "name": "Output",
  "options": {
    "payload": "=http_request_slug"
  }
}
```

The `payload` value is a Tines formula. `=http_request_slug` returns the full body of that action. Use `=LAST_ACTION_SLUG` to return the final action's output, or build a custom object:

```json
"payload": {
  "folder_id": "=get_folder.body.files[0].id",
  "folder_name": "=get_folder.body.files[0].name"
}
```

**Links format (positional indices, not GUIDs):**

Inside a GroupAgent, links use the array index of agents (0-based), not GUIDs:

```json
"links": [
  { "source": 0, "receiver": 2 },
  { "source": 2, "receiver": 3 },
  { "source": 3, "receiver": 1 }
]
```

Always link: `GroupInput (0) → first action (2) → ... → last action → GroupOutput (1)`.

**Accessing input parameters inside GroupAgent actions:**

In HTTP Request and EventTransform options, access input parameters via `input.slug_name`:

```
<<input.channel_id>>
<<input.message>>
```

For EventTransformationAgent with `mode: "message_only"` and Python:

```python
# In the Python script:
# Access via the options field (not input.slug directly)
# Use customize_output to post-process with Tines formula:
```

```json
{
  "type": "Agents::EventTransformationAgent",
  "options": {
    "mode": "message_only",
    "loop": false,
    "payload": {
      "result": "=Python script result"
    }
  }
}
```

Use the `customize_output` field on EventTransformationAgent to apply Tines formulas after Python runs — `OUTPUT.output` refers to the Python result, and `input.slug` refers to GroupInput parameters:

```json
"customize_output": {
  "jira_key": "=WHERE(OUTPUT.output.matches, \"group\", \"jira_key\")[0]"
}
```

**Complete single-API-call GroupAgent example:**

```json
{
  "type": "Agents::GroupAgent",
  "name": "PostSlackMessage",
  "description": "Post a message to a Slack channel. Call this to send status updates or notifications to the incident channel.",
  "options": {
    "channel_id": "",
    "message": ""
  },
  "group": {
    "agents": [
      {
        "type": "Agents::GroupInputAgent",
        "name": "Input",
        "options": {
          "options": [
            { "name": "Channel ID", "slug": "channel_id", "type": "TEXT", "required": true },
            { "name": "Message", "slug": "message", "type": "TEXT", "required": true }
          ]
        }
      },
      {
        "type": "Agents::GroupOutputAgent",
        "name": "Output",
        "options": { "payload": "=post_message" }
      },
      {
        "type": "Agents::HTTPRequestAgent",
        "name": "Post Message",
        "options": {
          "url": "https://slack.com/api/chat.postMessage",
          "method": "post",
          "content_type": "application/json",
          "payload": {
            "channel": "<<input.channel_id>>",
            "text": "<<input.message>>"
          },
          "headers": {
            "Authorization": "Bearer <<CREDENTIAL.slack_bot_token>>"
          },
          "emit_failure_event": true
        }
      }
    ],
    "links": [
      { "source": 0, "receiver": 2 },
      { "source": 2, "receiver": 1 }
    ],
    "diagram_layout": "{}"
  }
}
```

**Multi-step GroupAgent example (fetch → transform → return):**

```json
{
  "type": "Agents::GroupAgent",
  "name": "GetJiraKeyFromChannel",
  "description": "Gets the Jira ticket key associated with a Slack channel. Call this at the start of any backup to find which ticket to attach files to.",
  "options": { "channel_id": "" },
  "group": {
    "agents": [
      {
        "type": "Agents::GroupInputAgent",
        "name": "Input",
        "options": {
          "options": [
            { "name": "Channel ID", "slug": "channel_id", "type": "TEXT", "required": true }
          ]
        }
      },
      {
        "type": "Agents::GroupOutputAgent",
        "name": "Output",
        "options": { "payload": "=extract_jira_key" }
      },
      {
        "type": "Agents::HTTPRequestAgent",
        "name": "Get Channel Info",
        "options": {
          "url": "https://slack.com/api/conversations.info?channel=<<input.channel_id>>",
          "method": "get",
          "headers": { "Authorization": "Bearer <<CREDENTIAL.slack_bot_token>>" },
          "emit_failure_event": true
        }
      },
      {
        "type": "Agents::EventTransformationAgent",
        "name": "Extract Jira Key",
        "options": {
          "mode": "message_only",
          "loop": false,
          "payload": {
            "script": "import re\ntopic = input.get('topic', '')\nmatch = re.search(r'([A-Z]+-[0-9]+)', topic)\noutput = {'jira_key': match.group(1) if match else None}",
            "input": {
              "topic": "<<get_channel_info.body.channel.topic.value>>"
            }
          }
        }
      }
    ],
    "links": [
      { "source": 0, "receiver": 2 },
      { "source": 2, "receiver": 3 },
      { "source": 3, "receiver": 1 }
    ],
    "diagram_layout": "{}"
  }
}
```

#### 5. `mcp` — Remote MCP Server

Connect to a remote Model Context Protocol (MCP) server via HTTP or SSE transport.

```json
{
  "type": "mcp",
  "name": "RemoteDataService",
  "transport": "http",
  "endpoint": "https://api.example.com/mcp",
  "authentication": {
    "type": "bearer",
    "token": "<<CREDENTIAL.mcp_token>>"
  }
}
```

```json
{
  "authentication": {
    "type": "oauth",
    "credential": "<<CREDENTIAL.mcp_oauth>>"
  }
}
```

| Field | Required | Description |
|---|---|---|
| `type` | yes | `"mcp"` |
| `name` | yes | Display name for this tool |
| `transport` | yes | `"http"` or `"sse"` |
| `endpoint` | yes | URL of the MCP server |
| `authentication.type` | yes | `"bearer"` or `"oauth"` |
| `authentication.token` | bearer only | Use `<<CREDENTIAL.name>>` — never hardcode |

#### 5. Custom Function Tools

Define your own tool with a JSON Schema describing its parameters. Tines executes these as part of the action's local logic.

```json
{
  "type": "function",
  "function": {
    "name": "lookup_customer",
    "description": "Look up a customer by their email address and return their account details",
    "parameters": {
      "type": "object",
      "properties": {
        "email": {
          "type": "string",
          "description": "The customer's email address"
        },
        "include_history": {
          "type": "boolean",
          "description": "Whether to include purchase history"
        }
      },
      "required": ["email"]
    }
  }
}
```

**Important:** The description field is critical — the AI uses it to decide when and how to call the tool. Be specific.

### How the Agentic Loop Works

When tools are present:

1. AI receives the prompt and the tool definitions
2. AI decides if it needs a tool — if yes, it emits a tool call (tool name + input parameters)
3. Tines executes the tool and returns the result to the AI
4. AI decides: call another tool, or produce a final answer
5. Loop continues until the AI produces a final response, timeout is hit, or retries are exhausted

This is the **agentic loop** — the AI autonomously decides the sequence of steps.

**Controlling loop behaviour:**
- Keep `timeout` generous enough for multi-step tasks (e.g. 120s for complex chains)
- Use `system_instructions` to guide when to stop: *"Once you have the enrichment data, classify the alert and return your answer. Do not make more than 2 tool calls."*
- `retries` controls how many times the full loop restarts on failure, not how many tool calls are allowed

---

## Output Structure — Structured JSON Output

Use `output_structure` to force the AI to return a specific JSON structure. This is the most reliable way to get machine-readable output.

```json
"output_structure": {
  "type": "object",
  "properties": {
    "verdict": {
      "type": "string",
      "enum": ["malicious", "benign", "unknown"]
    },
    "indicators": {
      "type": "array",
      "items": { "type": "string" }
    },
    "recommended_action": {
      "type": "string"
    }
  },
  "required": ["verdict", "recommended_action"]
}
```

When `output_structure` is set:
- The model's response is validated against the schema
- The `output` field in the emitted event is a parsed JSON object (not a string)
- Use this for downstream formula access: `<<classify_alert.output.verdict>>`

---

## Emitted Event Structure

### Task Mode (no tools, no output_schema)

```json
{
  "output": "This alert appears to be a true positive based on...",
  "metadata": {
    "input_tokens": 450,
    "output_tokens": 120,
    "credits_used": 2,
    "remaining_credits": 4997,
    "model": "eu.anthropic.claude-3-7-sonnet-20250219",
    "duration": 3200
  }
}
```

### Task Mode with output_schema

```json
{
  "output": {
    "classification": "true_positive",
    "confidence": 0.92,
    "reasoning": "The source IP matches known threat actor infrastructure..."
  },
  "metadata": { ... }
}
```

The `output` field is a parsed JSON object — reference fields directly:
```
<<classify_alert.output.classification>>
<<classify_alert.output.confidence>>
```

### Task Mode with Tools (agentic)

```json
{
  "output": "Based on enrichment data, the IP 1.2.3.4 is associated with...",
  "steps": [
    {
      "role": "agent",
      "text": "I need to enrich this IP address before classifying.",
      "tool_name": null,
      "inputs": null,
      "output": null
    },
    {
      "role": "tool",
      "text": null,
      "tool_name": "EnrichIPAddress",
      "inputs": { "ip": "1.2.3.4" },
      "output": "{ \"reputation\": \"malicious\", \"country\": \"CN\", \"asn\": 12345 }"
    },
    {
      "role": "agent",
      "text": "The IP is flagged as malicious. Classification: true_positive.",
      "tool_name": null,
      "inputs": null,
      "output": null
    }
  ],
  "metadata": {
    "input_tokens": 1943,
    "output_tokens": 417,
    "credits_used": 5,
    "remaining_credits": 4759,
    "model": "eu.anthropic.claude-3-7-sonnet-20250219",
    "duration": 8400
  }
}
```

### Referencing Steps in Formulas

```
<<ai_agent_action.steps[0].role>>           # "agent"
<<ai_agent_action.steps[1].tool_name>>      # "EnrichIPAddress"
<<ai_agent_action.steps[1].inputs.ip>>      # "1.2.3.4"
<<ai_agent_action.steps[1].output>>         # Raw tool output string

<<ai_agent_action.metadata.credits_used>>
<<ai_agent_action.metadata.remaining_credits>>
<<ai_agent_action.metadata.duration>>
```

### Metadata Fields

| Field | Type | Description |
|---|---|---|
| `input_tokens` | integer | Tokens consumed by the prompt and context |
| `output_tokens` | integer | Tokens in the model's response |
| `credits_used` | integer | Tines AI credits consumed by this run |
| `remaining_credits` | integer | Credits remaining in the account after this run |
| `model` | string | Exact model ID that ran |
| `duration` | float | Total execution time in milliseconds |

---

## Usage Alerts

Configure per-action alerts to control runaway credit consumption.

```json
"alerts": [
  {
    "type": "notify",
    "threshold_tokens": 50000,
    "period": "daily"
  },
  {
    "type": "disable_action",
    "threshold_tokens": 100000,
    "period": "monthly"
  }
]
```

### Alert Types

| Type | Behaviour |
|---|---|
| `notify` | Send notification when threshold is reached; execution continues |
| `disable_action` | Send notification AND disable the action to prevent further use |

### Period Options

`"daily"` | `"weekly"` | `"monthly"` | `"all_time"`

### When Credits Run Out

If a `disable_action` threshold is hit, the action is automatically disabled and will not run until re-enabled. Plan `disable_action` thresholds conservatively for production actions.

---

## Vision / Image Input

Supported by **Claude models only**.

### Single Image

```json
"image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
```

### Multiple Images

```json
"image": [
  "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "data:image/png;base64,iVBORw0KGgo..."
]
```

### Supported Formats

PNG, JPEG, GIF, WEBP

### Usage Pattern

Reference a base64-encoded image from an upstream action:
```
"image": "<<get_screenshot.body.image_base64>>"
```

Or from an email attachment:
```
"image": "<<receive_email.attachments[0].base64>>"
```

---

## Error Handling

### Always Set `emit_failure_event`

```json
"emit_failure_event": "on_error_response"
```

Without this, AI Agent failures (timeout, invalid schema, credits exhausted) silently drop the event.

### Common Failure Causes

| Cause | Result |
|---|---|
| Timeout exceeded | Failure event emitted if configured |
| Retries exhausted | Failure event emitted if configured |
| `output_schema` mismatch | Failure event — AI could not conform to schema |
| MCP authentication failure | Failure event |
| Credits exhausted / action disabled | Action skipped entirely |

### Downstream Error Handling Pattern

```
AI Agent ──[success]──→ Process Output
         ──[failure]──→ Trigger: Did AI fail?
                              │
                              ├─[timeout]──→ Retry with simplified prompt
                              └─[other]───→ Alert analyst
```

---

## Prompting Patterns for Tines

### Pattern: Structured Output via instructions + output_structure

```json
{
  "instructions": "You are a security analyst. Respond only with valid JSON matching the provided schema. Do not include explanation or markdown outside the JSON.",
  "output_structure": {
    "type": "object",
    "properties": {
      "verdict": { "type": "string", "enum": ["malicious", "benign"] },
      "confidence": { "type": "number" },
      "summary": { "type": "string" }
    },
    "required": ["verdict", "confidence", "summary"]
  }
}
```

### Pattern: Passing Upstream Event Data

```json
{
  "prompt": "Summarise this alert and suggest a response:\n\nAlert title: <<trigger.body.title>>\nSeverity: <<trigger.body.severity>>\nRaw data: <<JSON_STRINGIFY(trigger.body)>>"
}
```

Use `<<JSON_STRINGIFY(action.body)>>` to pass entire objects cleanly.

### Pattern: Agentic Loop with Guardrails

```json
{
  "system_instructions": "You are an IP enrichment agent. Look up the provided IP using the enrich_ip tool. Once you have the result, classify the IP as malicious, suspicious, or clean. Return your classification immediately after ONE tool call. Do not make more than one tool call.",
  "tools": [
    { "type": "send_to_story", "name": "EnrichIP", "timeout_seconds": 30 }
  ]
}
```

### Pattern: Fallback for Missing Data

```json
{
  "prompt": "<<IF_ERROR(trigger.body.alert_description, 'No description provided')>>",
  "system_instructions": "If no description is provided, return {\"classification\": \"needs_review\", \"reason\": \"insufficient data\"}."
}
```

### Pattern: Chat System Instructions

```
"You are a [role] for [company/system].

Your goal: [specific task/outcome]
Scope: [what you can and cannot do]
Tools available: [list tools and when to use each]
Success condition: [explicit statement of when to consider the task complete]

Do not discuss topics outside your scope. If asked about something outside your scope, politely redirect."
```

---

## Best Practices for AI Agents

1. **Always pin the model** — omitting `model` uses Tines' default which may change. Pin explicitly for production.

2. **Use `output_schema` for machine-readable output** — parsing free text downstream is fragile. Define a schema and reference `action.output.field` directly.

3. **Set `emit_failure_event: "on_error_response"`** — AI Agent failures must be catchable.

4. **Keep `temperature` low for structured tasks** — 0.1–0.3 for classification, extraction, JSON output. Higher only for creative/generative tasks.

5. **Use `system_instructions` to define the output contract** — tell the model its role, what format to respond in, and what to do when it doesn't know.

6. **Give tools specific descriptions** — the AI uses tool descriptions to decide when to call them. Vague descriptions cause wrong tool selection.

7. **Use `think` tool for complex multi-step reasoning** — it costs credits but produces better results for tasks requiring planning.

8. **Set usage alerts on every AI Agent action** — use `notify` at a reasonable threshold and `disable_action` as a safety ceiling.

9. **Test with `temperature: 0` first** — deterministic output makes it easier to validate the schema and logic before introducing variability.

10. **Use `<<JSON_STRINGIFY(action.body)>>` to pass structured data** — cleaner than trying to interpolate multiple fields individually.

11. **Prefer GroupAgent tools over `send_to_story`** — GroupAgents are embedded directly in the LLMAgent, require no cross-story wiring, and give the AI explicit control over inputs. Use `send_to_story` only when the tool genuinely needs to be shared across multiple stories.

12. **Replace multi-action chains with an LLMAgent + GroupAgent tools** — if a command triggers a long sequence of HTTP calls that all serve one goal (e.g. "back up this channel"), collapse the chain into one LLMAgent orchestrator. The AI handles sequencing; each GroupAgent wraps one API operation. This reduces action count, improves readability, and makes the logic easier to change.

13. **`tools` goes on the agent, not in `options`** — placing `tools` inside `options` causes silent failure. The array sits at the top level of the agent JSON object alongside `type`, `name`, and `options`.

14. **GroupInputAgent is always index 0, GroupOutputAgent always index 1** — links use positional indices. Start action agents at index 2. Always link: Input (0) → first action (2) → ... → Output (1).
