# Task Request Contract (Step 44)

- **Fields**: `task_request_id`, `project_id`, `workspace_id`, `session_id`, `request_origin`, `request_text`, `requested_output_kind`, `explicit_provider_preference`, `explicit_local_preference`, `allow_external_processing`, `status`, `revision`, `created_at`, `updated_at`.
- **Bounds**: `request_text` 1–32,000 UTF-8 characters, no NUL characters, no renderer-supplied routing scores or safety overrides.
- **Persistence**: Stored locally in `sovereign.sqlite3` (`sovereign_task_requests`); never uploaded externally.
