# Toolchain Version Matrix

> **Status:** Phase 2 Step 12 — Approved baseline

| Tool | Exact Version | Policy | Purpose | Required Now | Verified |
|---|---|---|---|---|---|
| Node.js | 26.6.0 | Exact Step 12 baseline | Future Node workspace | Yes | Yes |
| pnpm | 11.20.0 | Exact | Workspace and lockfile | Yes | Yes |
| Python | 3.14.6 | Backend range >=3.14,<3.16 | Bootstrap and backend | Yes | Yes |
| uv | 0.12.1 | Exact for lockfile generation | Python project management | Yes | Yes |
| pytest | 9.1.1 (resolved) | >=9.1,<10 (manifest range) | Foundation tests | Yes | Yes |
| git | 2.55.0.windows.2 | Required capability set | Version control | Yes | Yes |

## Step 12 Baseline Observation Record

| Field | Value |
|---|---|
| Operating system | Windows |
| Architecture | x86_64 |
| Shell | PowerShell (cmd) |
| Verification date | Phase 2 Step 12 |
| Node observed | v26.6.0 |
| pnpm observed | 11.20.0 |
| Python observed | 3.14.6 |
| uv observed | 0.12.1 (329541a50) |
| pytest observed (resolved) | 9.1.1 |
| git observed | 2.55.0.windows.2 |
| All versions match | Yes |

## Toolchain Update Process

See: [`docs/sovereign/engineering/dependencies/TOOLCHAIN_VERSION_POLICY.md`](../dependencies/TOOLCHAIN_VERSION_POLICY.md)

Toolchain updates require separate review and lockfile regeneration. Do not bundle toolchain updates with application dependency changes.

## Revised Decisions (Step 12 Baseline)

The original Step 11 approved versions (Node 24.18.0, Python 3.13.14, pnpm 11.10.0, uv 0.11.28) were revised in Step 12 to match the latest installed tools on the development workstation, per project-owner Option B approval. The approved revisions are recorded in SOV-DEC-159 through SOV-DEC-163 in the Decision Ledger.
