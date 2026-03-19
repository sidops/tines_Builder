# Formulas

Tines formulas are used inside action `options` fields to reference data, perform calculations, and control logic.

---

## Syntax: Value References

Use double angle brackets to insert a formula value into any text field:

```
<<action_slug.field>>
<<CREDENTIAL.name>>
<<RESOURCE.name>>
```

In dedicated formula fields (not text), use the value directly without brackets.

---

## Operators

### Comparison (return TRUE/FALSE)

| Operator | Meaning |
|---|---|
| `a = b` | Equal to |
| `a != b` | Not equal to |
| `a > b` | Greater than |
| `a >= b` | Greater than or equal |
| `a < b` | Less than |
| `a <= b` | Less than or equal |

### Logical

| Operator | Meaning |
|---|---|
| `a && b` or `a AND b` | Logical AND (lazy — stops at first false) |
| `a \|\| b` or `a OR b` | Logical OR (lazy — stops at first true) |

### Arithmetic

| Operator | Meaning |
|---|---|
| `a + b` | Addition |
| `a - b` | Subtraction |
| `a * b` | Multiplication |
| `a / b` | Division |

### String

| Operator | Meaning |
|---|---|
| `a & b` | Concatenate strings |

### Pipeline

```
func1() |> func2(%)
```

The `|>` operator passes the left result as `%` into the right expression. Avoids deep nesting.

Example:
```
SPLIT(my_action.body.csv, ",") |> MAP(%, UPCASE(%))
```

---

## Data Types

```
"text"            # String — double or single quotes
'also text'
TRUE              # Boolean (only FALSE and NULL are falsy)
FALSE
NULL
123               # Integer
123.45            # Decimal
-42               # Negative
[1, 2, 3]         # Array
{key: "value"}    # Object
```

---

## Data Referencing Contexts

### Upstream Action Events

Reference the output of any upstream action by its slug:

```
<<action_slug.field>>
<<action_slug.body.nested.field>>
<<action_slug.body.results[0].name>>
```

Slugs are lowercase versions of action names with specials replaced by underscores.

### Credentials

```
<<CREDENTIAL.api_key>>
<<CREDENTIAL.aws_secret>>
<<CREDENTIAL.tines_api_key>>
```

Values are substituted at runtime. Never appear in exported JSON.

### Resources

```
<<RESOURCE.domain_name>>
<<RESOURCE.allowed_ips>>
<<RESOURCE.config_json>>
```

Returns the resource value at runtime.

### Pages (Form Submissions)

```
<<PAGE.form_name.field_name>>
```

Access data submitted via a Tines Page form.

### META — System Context

```
<<META.tenant_domain>>    # e.g. "yourcompany.tines.com"
<<META.team_id>>          # Numeric team ID
<<META.story_id>>         # Current story ID
<<META.action_id>>        # Current action ID
<<META.story_run_id>>     # Current run GUID
<<META.event_payload>>    # Complete current event as object
```

### INFO — Environment Queries

```
<<INFO.credential_names>>    # Array of available credential names
<<INFO.resource_ids>>        # Array of available resource IDs
<<INFO.record_fields>>       # Record type field definitions
```

### LOOP — Inside Send to Story Loops

```
<<LOOP.value>>       # Current array element (object, string, number — whatever's in the array)
<<LOOP.index>>       # Current index, 0-based
```

Only valid inside a Send to Story action with a `loop` field set.

### PAGINATE — Inside HTTP Request Pagination

```
<<PAGINATE.previous_response>>    # Full response event from previous page request
<<PAGINATE.current_index>>        # Current page index
```

Used in the `has_more` condition and `payload`/`url` fields of HTTP Request actions to drive pagination.

### LOCAL — Pre-computed Values

```
<<LOCAL.calculated_value>>
<<LOCAL.normalised_ip>>
```

Defined in the `local_values` array of `customize_event_emitting`. Computed once upfront and reusable anywhere in the action's options.

```json
"customize_event_emitting": {
  "local_values": [
    {
      "name": "normalised_ip",
      "value": "<<DOWNCASE(trigger.body.source_ip)>>"
    }
  ]
}
```

---

## Tag Syntax (Text Fields Only)

Tags allow conditional and iterative logic inside text-mode fields.

### If / Else

```
<if><<trigger.severity = "high">></if>
  URGENT: High severity alert received
<else>
  Standard alert received
</endif>
```

With elseif:

```
<if><<trigger.severity = "critical">></if>
  P1 — Critical
<elseif><<trigger.severity = "high">></elseif>
  P2 — High
<else>
  P3 — Standard
</endif>
```

### For Loops (in text fields)

```
<for><<get_results.body.items>></for>
  - <<LOOP.value.name>>: <<LOOP.value.score>>
<endfor>
```

### Raw (Escape Interpolation)

```
<raw>This will not be interpolated: <<action.field>></raw>
```

---

## Formula vs Text Mode

| Context | Mode | Use when |
|---|---|---|
| Most `options` string fields | Text | You want to embed references inline with other text |
| Payload value fields | Formula | You want to pass a raw object, array, or computed value |
| `rules[].value` in Trigger | Formula | You want a dynamic comparison value |
| `loop` in Send to Story | Formula | You must reference an array directly |

In formula mode, the entire field is evaluated as a single expression — no surrounding text.

---

## LAMBDA (Custom Functions)

Define a reusable anonymous function:

```
LAMBDA(x, x * 2)                           # Single argument
LAMBDA(x, y, x + y)                        # Multiple arguments
MAP([1, 2, 3], LAMBDA(x, x * 2))           # Returns [2, 4, 6]
```

---

## Common Patterns

### Null safety

```
<<IF(INCLUDE([NULL, ""], trigger.body.value), "default", trigger.body.value)>>
```

### Conditional field

```
<<IF(trigger.body.critical = TRUE, "P1", "P2")>>
```

### Array to string

```
<<JOIN(get_results.body.items, ", ")>>
```

### Extract nested field safely

```
<<IF_ERROR(get_data.body.result.id, "unknown")>>
```

### Dynamic URL construction

```
<<RESOURCE.base_url & "/api/v2/alerts/" & trigger.body.alert_id>>
```
