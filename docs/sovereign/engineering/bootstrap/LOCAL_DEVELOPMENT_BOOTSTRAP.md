# Local Development Bootstrap

> **Status:** Phase 2 Step 12
> **Applies to:** Sovereign AI Studio development environment

---

## Supported Platforms

- Windows (primary, verified in Step 12)
- macOS (planned Phase 3)
- Linux (planned Phase 3)

---

## Approved Tool Versions

| Tool | Required Version |
|---|---|
| Node.js | 26.6.0 |
| pnpm | 11.20.0 |
| Python | 3.14.6 |
| uv | 0.12.1 |
| git | Any recent version |

---

## Tool Installation Boundary

Installing Node.js, Python, pnpm, and uv is a workstation-management action, not a repository operation. The bootstrap utility does not install global tools. Install tools using official sources before running bootstrap.

- **Node.js:** Use fnm, nvm, or official installer from nodejs.org
- **pnpm:** `npm install -g pnpm` after Node is installed
- **Python:** Use pyenv, uv python install, or official installer from python.org
- **uv:** Official release from docs.astral.sh/uv

---

## Environment Verification (Read-Only, No Network)

```bash
python scripts/bootstrap.py check
```

This verifies tool versions, required files, configuration safety, lockfiles, and secret protection. It is read-only and makes no network calls.

---

## Dependency Synchronization

**Offline mode (default — uses local package caches):**
```bash
python scripts/bootstrap.py sync --offline
```

**Network-assisted mode (requires project-owner approval):**
```bash
python scripts/bootstrap.py sync --allow-network
```

---

## Run Foundation Tests

```bash
uv run --project services/sovereign-backend pytest -p no:cacheprovider tests/foundation
```

---

## Run Legacy ForgeMind Tests

```bash
python -m pytest -p no:cacheprovider tests/
```

---

## Run Combined Test Suite

```bash
python -m pytest -p no:cacheprovider
```

---

## Bootstrap Doctor (Extended Diagnostics)

```bash
python scripts/bootstrap.py doctor
```

---

## No-Secret Rule

Never create a `.env` file with real credentials. Never commit real API keys, tokens, or passwords. See: `docs/sovereign/engineering/SECRETS_AND_CREDENTIALS_POLICY.md`

---

## No-Model-Download Rule

The bootstrap does not download model files. Models are data assets managed separately with explicit user approval.

---

## Current Limitations

- No desktop application exists (Phase 3)
- No Python backend source exists (Phase 4)
- No provider integration exists
- No database exists
- No CI is configured

---

## Next Step

**Phase 3, Step 13: Electron, React, and TypeScript Desktop Foundation**
