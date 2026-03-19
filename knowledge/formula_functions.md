# Formula Functions

200+ built-in functions grouped by category. All functions are called in UPPER_CASE.

---

## Text Functions

| Function | Signature | Description |
|---|---|---|
| `UPCASE` | `UPCASE(str)` | Convert to uppercase |
| `DOWNCASE` | `DOWNCASE(str)` | Convert to lowercase |
| `TRIM` | `TRIM(str)` | Remove leading/trailing whitespace |
| `TRIM_LEFT` | `TRIM_LEFT(str)` | Remove leading whitespace |
| `TRIM_RIGHT` | `TRIM_RIGHT(str)` | Remove trailing whitespace |
| `APPEND` | `APPEND(str1, str2)` | Concatenate two strings |
| `PREPEND` | `PREPEND(str, prefix)` | Prepend a string |
| `SPLIT` | `SPLIT(str, delimiter)` | Split into array |
| `JOIN` | `JOIN(array, delimiter)` | Join array into string |
| `REPLACE` | `REPLACE(str, find, replace)` | Replace first occurrence |
| `REPLACE_ALL` | `REPLACE_ALL(str, find, replace)` | Replace all occurrences |
| `REGEX_REPLACE` | `REGEX_REPLACE(str, pattern, replace)` | Replace via regex |
| `REGEX_EXTRACT` | `REGEX_EXTRACT(str, pattern)` | Extract first match |
| `REGEX_EXTRACT_ALL` | `REGEX_EXTRACT_ALL(str, pattern)` | Extract all matches as array |
| `SUBSTRING` | `SUBSTRING(str, start, length)` | Extract substring |
| `LEFT` | `LEFT(str, n)` | First n characters |
| `RIGHT` | `RIGHT(str, n)` | Last n characters |
| `LENGTH` | `LENGTH(str)` | String length |
| `CONTAINS` | `CONTAINS(str, substr)` | TRUE if str contains substr |
| `STARTS_WITH` | `STARTS_WITH(str, prefix)` | TRUE if str starts with prefix |
| `ENDS_WITH` | `ENDS_WITH(str, suffix)` | TRUE if str ends with suffix |
| `SLUGIFY` | `SLUGIFY(str)` | Convert to URL-safe slug |
| `ESCAPE` | `ESCAPE(str)` | Escape special characters |
| `UNESCAPE` | `UNESCAPE(str)` | Unescape special characters |
| `REPEAT` | `REPEAT(str, n)` | Repeat string n times |
| `PAD_LEFT` | `PAD_LEFT(str, length, char)` | Left-pad to length |
| `PAD_RIGHT` | `PAD_RIGHT(str, length, char)` | Right-pad to length |
| `STRIP_HTML` | `STRIP_HTML(str)` | Remove HTML tags |
| `IS_EMAIL` | `IS_EMAIL(str)` | TRUE if valid email format |
| `IS_URL` | `IS_URL(str)` | TRUE if valid URL format |
| `IS_IPV4` | `IS_IPV4(str)` | TRUE if valid IPv4 address |
| `IS_IPV6` | `IS_IPV6(str)` | TRUE if valid IPv6 address |
| `IP_IN_RANGE` | `IP_IN_RANGE(ip, cidr)` | TRUE if IP is in CIDR range |
| `TO_STRING` | `TO_STRING(value)` | Convert any value to string |
| `FORMAT` | `FORMAT(template, ...args)` | String interpolation |
| `COUNT_OCCURRENCES` | `COUNT_OCCURRENCES(str, substr)` | Count substr occurrences |
| `TRUNCATE` | `TRUNCATE(str, length)` | Truncate to length |
| `EXTRACT_EMAIL` | `EXTRACT_EMAIL(str)` | Extract email from string |
| `EXTRACT_URL` | `EXTRACT_URL(str)` | Extract URL from string |
| `EXTRACT_IP` | `EXTRACT_IP(str)` | Extract IP address from string |

---

## Logic Functions

| Function | Signature | Description |
|---|---|---|
| `IF` | `IF(condition, true_val, false_val)` | Conditional — lazy evaluation |
| `IF_ERROR` | `IF_ERROR(expr, fallback)` | Return fallback if expr errors |
| `AND` | `AND(a, b, ...)` | Logical AND — lazy |
| `OR` | `OR(a, b, ...)` | Logical OR — lazy |
| `NOT` | `NOT(a)` | Logical negation |
| `SWITCH` | `SWITCH(val, case1, result1, case2, result2, ..., default)` | Multi-case conditional |
| `ERROR` | `ERROR(message)` | Raise an error with message |

---

## Number Functions

| Function | Signature | Description |
|---|---|---|
| `PLUS` | `PLUS(a, b)` | Addition (same as `a + b`) |
| `MINUS` | `MINUS(a, b)` | Subtraction |
| `TIMES` | `TIMES(a, b)` | Multiplication |
| `DIVIDED_BY` | `DIVIDED_BY(a, b)` | Division |
| `MOD` | `MOD(a, b)` | Modulo (remainder) |
| `ABS` | `ABS(n)` | Absolute value |
| `ROUND` | `ROUND(n, decimals)` | Round to n decimal places |
| `CEIL` | `CEIL(n)` | Round up |
| `FLOOR` | `FLOOR(n)` | Round down |
| `MAX` | `MAX(a, b, ...)` or `MAX(array)` | Maximum value |
| `MIN` | `MIN(a, b, ...)` or `MIN(array)` | Minimum value |
| `SUM` | `SUM(array)` | Sum of array |
| `AVERAGE` | `AVERAGE(array)` | Mean of array |
| `MEDIAN` | `MEDIAN(array)` | Median of array |
| `RANDOM` | `RANDOM(min, max)` | Random number in range |
| `POWER` | `POWER(base, exp)` | Exponentiation |
| `SQRT` | `SQRT(n)` | Square root |
| `LOG` | `LOG(n)` | Natural logarithm |
| `SIN` | `SIN(n)` | Sine |
| `COS` | `COS(n)` | Cosine |
| `TAN` | `TAN(n)` | Tangent |
| `ASIN` | `ASIN(n)` | Arcsine |
| `ACOS` | `ACOS(n)` | Arccosine |
| `ATAN` | `ATAN(n)` | Arctangent |
| `TO_NUMBER` | `TO_NUMBER(str)` | Parse string to number |
| `IS_NUMBER` | `IS_NUMBER(val)` | TRUE if value is numeric |

---

## Array Functions

| Function | Signature | Description |
|---|---|---|
| `FILTER` | `FILTER(array, condition)` | Return elements where condition is TRUE |
| `MAP` | `MAP(array, expr)` | Transform each element |
| `SORT` | `SORT(array)` | Sort ascending |
| `SORT_BY` | `SORT_BY(array, field)` | Sort objects by field |
| `REVERSE` | `REVERSE(array)` | Reverse order |
| `UNIQUE` | `UNIQUE(array)` | Remove duplicates |
| `FLATTEN` | `FLATTEN(array)` | Flatten one level |
| `FLATTEN_DEEP` | `FLATTEN_DEEP(array)` | Flatten all levels |
| `FIRST` | `FIRST(array)` | First element |
| `LAST` | `LAST(array)` | Last element |
| `LENGTH` | `LENGTH(array)` | Array length |
| `INDEX_OF` | `INDEX_OF(array, value)` | First index of value (-1 if absent) |
| `INCLUDE` | `INCLUDE(array, value)` | TRUE if array contains value |
| `EXCLUDE` | `EXCLUDE(array, value)` | Remove all occurrences of value |
| `UNION` | `UNION(a, b)` | Combine two arrays, remove duplicates |
| `INTERSECTION` | `INTERSECTION(a, b)` | Elements present in both arrays |
| `DIFFERENCE` | `DIFFERENCE(a, b)` | Elements in a not in b |
| `GROUP_BY` | `GROUP_BY(array, field)` | Group array of objects by field value |
| `CHUNK_ARRAY` | `CHUNK_ARRAY(array, size)` | Split into sub-arrays of given size |
| `SLICE` | `SLICE(array, start, end)` | Sub-array from index start to end |
| `COMPACT` | `COMPACT(array)` | Remove NULL and empty values |
| `PLUCK` | `PLUCK(array, field)` | Extract one field from each object |
| `REJECT` | `REJECT(array, condition)` | Remove elements where condition is TRUE |
| `ANY` | `ANY(array, condition)` | TRUE if any element matches |
| `ALL` | `ALL(array, condition)` | TRUE if all elements match |
| `COUNT` | `COUNT(array, condition)` | Count elements matching condition |
| `REDUCE` | `REDUCE(array, expr, initial)` | Accumulate a value across elements |
| `ZIP` | `ZIP(a, b)` | Pair elements from two arrays |
| `ARRAY` | `ARRAY(a, b, ...)` | Create array from arguments |
| `RANGE` | `RANGE(start, end, step)` | Generate numeric range array |
| `TAKE` | `TAKE(array, n)` | First n elements |
| `DROP` | `DROP(array, n)` | All elements after first n |
| `SHUFFLE` | `SHUFFLE(array)` | Randomise order |

---

## Object Functions

| Function | Signature | Description |
|---|---|---|
| `KEYS` | `KEYS(object)` | Array of all keys |
| `VALUES` | `VALUES(object)` | Array of all values |
| `MERGE` | `MERGE(obj1, obj2)` | Shallow merge (obj2 wins on conflict) |
| `DEEP_MERGE` | `DEEP_MERGE(obj1, obj2)` | Recursive merge |
| `HAS_KEY` | `HAS_KEY(object, key)` | TRUE if key exists |
| `DELETE` | `DELETE(object, key)` | Remove key, return new object |
| `PICK` | `PICK(object, key1, key2, ...)` | Return object with only specified keys |
| `OMIT` | `OMIT(object, key1, key2, ...)` | Return object without specified keys |
| `FLATTEN_JSON` | `FLATTEN_JSON(object)` | Flatten nested object to dot-notation keys |
| `UNFLATTEN_JSON` | `UNFLATTEN_JSON(object)` | Expand dot-notation keys to nested object |
| `JSONPATH` | `JSONPATH(object, "$.path.to.field")` | Query JSON via JSONPath |
| `OBJECT` | `OBJECT(k1, v1, k2, v2, ...)` | Create object from key-value pairs |
| `RENAME_KEY` | `RENAME_KEY(object, old_key, new_key)` | Rename a key |
| `TO_OBJECT` | `TO_OBJECT(array, key_field, val_field)` | Convert array of objects to object |
| `IS_OBJECT` | `IS_OBJECT(val)` | TRUE if value is an object |

---

## Date and Time Functions

| Function | Signature | Description |
|---|---|---|
| `NOW` | `NOW()` | Current UTC timestamp |
| `TODAY` | `TODAY()` | Current UTC date |
| `DATE` | `DATE(year, month, day)` | Create a date |
| `DATE_PARSE` | `DATE_PARSE(str, format)` | Parse string to date |
| `DATE_FORMAT` | `DATE_FORMAT(date, format)` | Format date as string |
| `DATE_ADD` | `DATE_ADD(date, n, unit)` | Add time to date |
| `DATE_SUBTRACT` | `DATE_SUBTRACT(date, n, unit)` | Subtract time from date |
| `DATE_DIFF` | `DATE_DIFF(date1, date2, unit)` | Difference between dates |
| `YEAR` | `YEAR(date)` | Extract year |
| `MONTH` | `MONTH(date)` | Extract month (1-12) |
| `DAY` | `DAY(date)` | Extract day of month |
| `HOUR` | `HOUR(date)` | Extract hour (0-23) |
| `MINUTE` | `MINUTE(date)` | Extract minute |
| `SECOND` | `SECOND(date)` | Extract second |
| `UNIX_TIMESTAMP` | `UNIX_TIMESTAMP(date)` | Convert to Unix timestamp |
| `FROM_UNIX_TIMESTAMP` | `FROM_UNIX_TIMESTAMP(n)` | Convert from Unix timestamp |
| `IS_BEFORE` | `IS_BEFORE(date1, date2)` | TRUE if date1 is before date2 |
| `IS_AFTER` | `IS_AFTER(date1, date2)` | TRUE if date1 is after date2 |

**Common format strings:** `%Y-%m-%dT%H:%M:%SZ`, `%Y-%m-%d`, `%d/%m/%Y`, `%B %d, %Y`

---

## Hashing and Cryptographic Functions

| Function | Signature | Description |
|---|---|---|
| `MD5` | `MD5(str)` | MD5 hex digest |
| `SHA1` | `SHA1(str)` | SHA-1 hex digest |
| `SHA256` | `SHA256(str)` | SHA-256 hex digest |
| `SHA512` | `SHA512(str)` | SHA-512 hex digest |
| `HMAC_SHA256` | `HMAC_SHA256(message, key)` | HMAC-SHA256 hex digest |
| `HMAC_SHA512` | `HMAC_SHA512(message, key)` | HMAC-SHA512 hex digest |
| `JWT_SIGN` | `JWT_SIGN(payload, key, algorithm)` | Sign a JWT |
| `JWT_DECODE` | `JWT_DECODE(token)` | Decode JWT (unverified) |
| `JWT_VERIFY` | `JWT_VERIFY(token, key)` | Verify and decode JWT |
| `RSA_SIGN` | `RSA_SIGN(message, private_key)` | RSA signature |
| `RSA_VERIFY` | `RSA_VERIFY(message, signature, public_key)` | Verify RSA signature |
| `BASE64_ENCODE` | `BASE64_ENCODE(str)` | Base64 encode |
| `BASE64_DECODE` | `BASE64_DECODE(str)` | Base64 decode |
| `BASE64_URL_ENCODE` | `BASE64_URL_ENCODE(str)` | URL-safe base64 encode |
| `BASE64_URL_DECODE` | `BASE64_URL_DECODE(str)` | URL-safe base64 decode |

---

## Data Parsing and Conversion Functions

| Function | Signature | Description |
|---|---|---|
| `JSON_PARSE` | `JSON_PARSE(str)` | Parse JSON string to object |
| `JSON_STRINGIFY` | `JSON_STRINGIFY(val)` | Serialize to JSON string |
| `XML_PARSE` | `XML_PARSE(str)` | Parse XML string to object |
| `XML_STRINGIFY` | `XML_STRINGIFY(obj)` | Serialize to XML string |
| `YAML_PARSE` | `YAML_PARSE(str)` | Parse YAML string to object |
| `CSV_PARSE` | `CSV_PARSE(str)` | Parse CSV string to array of objects |
| `CSV_STRINGIFY` | `CSV_STRINGIFY(array)` | Serialize array of objects to CSV |
| `URL_ENCODE` | `URL_ENCODE(str)` | Percent-encode for URL |
| `URL_DECODE` | `URL_DECODE(str)` | Decode percent-encoded string |
| `HTML_ESCAPE` | `HTML_ESCAPE(str)` | Escape HTML special characters |
| `HTML_UNESCAPE` | `HTML_UNESCAPE(str)` | Unescape HTML entities |
| `GZIP` | `GZIP(str)` | Compress and base64 encode |
| `GUNZIP` | `GUNZIP(str)` | Decompress from base64 gzip |
| `EML_PARSE` | `EML_PARSE(base64)` | Parse .eml email file |
| `MSG_PARSE` | `MSG_PARSE(base64)` | Parse Outlook .msg file |
| `LDIF_PARSE` | `LDIF_PARSE(str)` | Parse LDIF format |
| `HEX_ENCODE` | `HEX_ENCODE(str)` | Hex encode |
| `HEX_DECODE` | `HEX_DECODE(str)` | Hex decode |
| `BINARY_TO_STRING` | `BINARY_TO_STRING(bytes)` | Convert binary to string |
| `STRING_TO_BINARY` | `STRING_TO_BINARY(str)` | Convert string to binary |

---

## Utility Functions

| Function | Signature | Description |
|---|---|---|
| `CHOOSE` | `CHOOSE(array)` | Return random element from array |
| `UUID` | `UUID()` | Generate random UUID v4 |
| `TYPE_OF` | `TYPE_OF(val)` | Return type as string: `"string"`, `"number"`, `"boolean"`, `"array"`, `"object"`, `"null"` |
| `IS_NULL` | `IS_NULL(val)` | TRUE if value is NULL |
| `IS_BLANK` | `IS_BLANK(val)` | TRUE if NULL, empty string, or empty array |
| `IS_PRESENT` | `IS_PRESENT(val)` | TRUE if not NULL and not empty |
| `LAMBDA` | `LAMBDA(arg, expr)` | Define anonymous function |
| `COALESCE` | `COALESCE(a, b, ...)` | Return first non-null value |
| `PIPE` | Via `\|>` operator | Pass result as `%` to next expression |
