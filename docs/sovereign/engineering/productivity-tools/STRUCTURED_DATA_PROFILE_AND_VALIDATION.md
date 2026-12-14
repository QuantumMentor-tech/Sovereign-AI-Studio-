# Structured Data Profile and Validation

- **XML Security**: Blocks `<!DOCTYPE`, `<!ENTITY` (XXE), `XInclude`, and nesting depth > 100.
- **JSON/JSONL**: Enforces max 10 MiB input and nesting depth <= 100; malformed JSONL lines are recorded as warnings without crashing.
- **Declarative Validation**: Supports `required`, `minimum`, `maximum`, `min_length`, `max_length`, `allowed_values`, and `unique` without user-supplied regexes, Python, or SQL.
