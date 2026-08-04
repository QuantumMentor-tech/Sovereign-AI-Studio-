# Sovereign AI Studio — Foundation Tests

> **Purpose:** Validate the Phase 2 Step 12 repository bootstrap state
> **Runner:** `uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation`
> **Group:** B — Sovereign Foundation Tests (separate from ForgeMind legacy tests)

These tests verify:
- Toolchain version contracts
- Workspace boundary contracts
- Configuration profile safety
- Manifest integrity
- Secret protection
- ForgeMind legacy preservation
- Bootstrap utility behavior

They do not import Sovereign application modules (none exist yet).
They do not require network access, GPU, model files, or credentials.
