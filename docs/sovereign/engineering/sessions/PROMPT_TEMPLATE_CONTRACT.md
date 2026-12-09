# Prompt Template Contract

**Phase 6, Step 35**

## 1. Template Kinds & Status

- `template_kind`: `system`, `instruction`, `user`
- `status`: `active`, `archived` (soft-archive only; no hard deletion)

## 2. Fields & Validation

- Fields: `template_id`, `project_id`, `workspace_id`, `name`, `description`, `template_kind`, `content`, `status`, `revision`, `created_at`, `updated_at`, `archived_at`
- `name`: 1–120 characters
- `description`: max 2,000 characters
- `content`: 1–16,000 UTF-8 characters (non-blank)
- No NUL or disallowed control characters (only `\n`, `\r`, `\t` allowed)
- No executable template expressions (`{{...}}`, `<%...%>`, `${...}`, `$(...)`, `<script`, `eval(`, `exec(`, `__import__`)
- Updates, archive, and restore enforce optimistic concurrency via `expected_revision`
