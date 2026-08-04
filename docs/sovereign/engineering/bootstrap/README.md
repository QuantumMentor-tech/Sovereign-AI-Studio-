# Sovereign AI Studio Bootstrap Documentation

> **Status:** Phase 2 Step 12 — Bootstrap complete
> **Current Step:** Phase 2, Step 12: Local Development Bootstrap and Baseline Tests
> **Next Step:** Phase 3, Step 13: Electron, React, and TypeScript Desktop Foundation

---

## Purpose

This directory contains the bootstrap documentation for the Sovereign AI Studio development environment.

## Documents

| Document | Purpose |
|---|---|
| [`LOCAL_DEVELOPMENT_BOOTSTRAP.md`](LOCAL_DEVELOPMENT_BOOTSTRAP.md) | Developer setup guide |
| [`TOOLCHAIN_VERSION_MATRIX.md`](TOOLCHAIN_VERSION_MATRIX.md) | Exact approved tool versions |
| [`BASELINE_TEST_STRATEGY.md`](BASELINE_TEST_STRATEGY.md) | Test group separation and regression rules |
| [`CLEAN_ENVIRONMENT_REPRODUCTION.md`](CLEAN_ENVIRONMENT_REPRODUCTION.md) | Clean environment verification process |
| [`BOOTSTRAP_TROUBLESHOOTING.md`](BOOTSTRAP_TROUBLESHOOTING.md) | Common failure states and remediation |
| [`BASELINE_TEST_RESULTS_TEMPLATE.md`](BASELINE_TEST_RESULTS_TEMPLATE.md) | Template for recording test results |
| [`BOOTSTRAP_MANIFEST.json`](BOOTSTRAP_MANIFEST.json) | Machine-readable bootstrap state manifest |

## Quick Start

```bash
# Verify environment (read-only, no network)
python scripts/bootstrap.py check

# Extended diagnostics
python scripts/bootstrap.py doctor

# Run foundation tests
uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation

# Run legacy ForgeMind tests
python -m pytest -p no:cacheprovider tests/

# Run combined suite
python -m pytest -p no:cacheprovider
```

## Approved Tool Versions (Step 12 Baseline)

| Tool | Version |
|---|---|
| Node.js | 26.6.0 |
| pnpm | 11.20.0 |
| Python | 3.14.6 |
| uv | 0.12.1 |
| pytest | 9.1.1 |
