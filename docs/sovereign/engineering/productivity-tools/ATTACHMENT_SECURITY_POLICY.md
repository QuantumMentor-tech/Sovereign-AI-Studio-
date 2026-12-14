# Attachment Security Policy

- Attachments are inspected as **metadata only** (`safe_filename`, `declared_content_type`, `size_bytes`, `inline`, `risk_state`).
- Dangerous extensions (`.exe`, `.dll`, `.bat`, `.ps1`, `.vbs`, `.js`, `.docm`, `.xlsm`, etc.) and double-extension disguises (e.g. `invoice.pdf.exe`) are classified `blocked-dangerous`.
- Archives are classified `blocked-archive` and never extracted.
