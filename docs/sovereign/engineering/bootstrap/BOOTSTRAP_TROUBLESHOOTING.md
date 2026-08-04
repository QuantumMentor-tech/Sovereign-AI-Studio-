# Bootstrap Troubleshooting

> **Status:** Phase 2 Step 12

---

## Tool Issues

### Node missing
**Symptom:** `node: command not found`
**Cause:** Node.js not installed or not on PATH
**Diagnostic:** `node --version`
**Remediation:** Install Node.js 26.6.0 via fnm, nvm, or official installer
**Stop condition:** Do not proceed until Node is installed

### Wrong Node version
**Symptom:** `[WARN] node: found X.X.X, required 26.6.0`
**Cause:** Different Node version active
**Diagnostic:** `node --version`; check `.node-version` file
**Remediation:** Use fnm/nvm to switch: `fnm use 26.6.0`

### pnpm missing
**Symptom:** `pnpm: command not found`
**Cause:** pnpm not installed globally
**Diagnostic:** `npm list -g pnpm`
**Remediation:** `npm install -g pnpm` (after enabling PowerShell execution policy if on Windows)

### Wrong pnpm version
**Symptom:** Version mismatch warning
**Remediation:** `npm install -g pnpm@11.20.0` — then regenerate `pnpm-lock.yaml`

### Python missing
**Symptom:** `python: command not found`
**Diagnostic:** Try `python3 --version` or `py --version`
**Remediation:** Install Python 3.14.6 via official installer or `uv python install 3.14.6`

### Wrong Python version
**Symptom:** Version mismatch warning
**Remediation:** Use pyenv or uv to activate 3.14.6: `uv python pin 3.14.6`

### uv missing
**Symptom:** `uv: command not found`
**Diagnostic:** Check PATH
**Remediation:** Install from official uv releases: docs.astral.sh/uv

### Wrong uv version
**Symptom:** Version mismatch
**Remediation:** Install exact version from uv GitHub releases. Regenerate `uv.lock` after upgrade.

### pytest resolution failure
**Symptom:** `uv sync` fails to resolve pytest
**Cause:** Offline cache missing or network blocked
**Remediation:** Run `python scripts/bootstrap.py sync --allow-network` (requires approval)

---

## Lockfile Issues

### Lockfile mismatch
**Symptom:** `pnpm install --frozen-lockfile` fails
**Cause:** Manifest changed without updating lockfile
**Remediation:** Run `pnpm install --lockfile-only` with approved pnpm version, review diff, commit

### uv.lock outdated
**Symptom:** `uv lock --check` fails
**Remediation:** Run `uv lock --project services/sovereign-backend`, review diff, commit

---

## Repository State Issues

### Dirty working tree
**Symptom:** Unexpected files in `git status`
**Diagnostic:** `git status --short`
**Remediation:** Commit or stash legitimate changes; investigate unexpected changes before proceeding

### JSON validation failure
**Symptom:** `json.JSONDecodeError` in bootstrap check
**Diagnostic:** `python -m json.tool <file>`
**Remediation:** Fix the JSON file. Do not regenerate manifests without reviewing the change.

---

## Windows-Specific Issues

### PowerShell execution policy
**Symptom:** `npm.ps1 cannot be loaded`
**Remediation:** `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Path separator in pyproject.toml
**Symptom:** uv fails to parse paths
**Diagnostic:** Check for backslashes in pyproject.toml
**Remediation:** Use forward slashes in TOML path values

### Unicode output error
**Symptom:** `charmap codec can't encode characters`
**Cause:** Windows console doesn't support Unicode emoji
**Remediation:** Already fixed — bootstrap.py uses ASCII-safe output characters

---

## Foundation Test Failures

### test_legacy_preservation fails
**Cause:** ForgeMind file may have been moved or modified
**Stop condition:** Stop immediately — investigate before committing

### test_secret_protection fails
**Cause:** Secret-like pattern detected in a tracked file
**Stop condition:** Stop — do not commit. Remove the secret. Rotate if already in history.

### test_manifest_integrity fails
**Cause:** A manifest claims something is implemented that is not
**Remediation:** Update the manifest to reflect actual state. Do not claim unimplemented features.

---

## Legacy Test Regression

If `python -m pytest` shows MORE than 11 failures:
1. Stop before committing
2. Compare failure names with the pre-Step-12 baseline
3. Any new failure blocks the commit
4. Investigate whether a governance file change broke something

---

## CLI Regression

If `python main.py --help` or `python main.py --status` behaves differently:
1. Stop before committing
2. Verify ForgeMind source files are unchanged
3. Check if any new file inadvertently conflicts with ForgeMind imports
