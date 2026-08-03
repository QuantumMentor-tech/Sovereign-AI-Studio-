# Monorepo Structure

> **Status:** Phase 2 Step 7 — Skeleton created, workspace not yet bootstrapped
> **Approval:** Approved for implementation

---

## 1. Purpose

This document describes the current and target repository structure for Sovereign AI Studio.

---

## 2. Transitional Repository State

The repository is **not yet a fully bootstrapped monorepo**. Phase 2 Step 7 establishes
directory and ownership boundaries only.

The following have NOT been added yet:
- Workspace manager (`pnpm-workspace.yaml`, `package.json` at root, etc.)
- TypeScript compiler configuration
- Python workspace/package configuration
- Lint and formatter rules
- CI workflow files
- Build system
- Application source code
- Service source code
- Package source code

These are added in later approved steps (Phase 2 Steps 8–12 and later phases).

---

## 3. Target Directory Tree

```
sovereign-ai-studio/ (repository root)
│
│   ← ForgeMind Studio remains here during transition
├── main.py                     ← Active ForgeMind entry point
├── src/                        ← Active ForgeMind modules
├── tests/                      ← Active ForgeMind tests (root/tests/)
├── config/                     ← Active ForgeMind configuration
├── data/                       ← ForgeMind data directory
├── checkpoints/                ← ForgeMind checkpoints
├── logs/                       ← ForgeMind logs
├── docs/                       ← Documentation (ForgeMind + Sovereign)
├── pyproject.toml              ← ForgeMind pytest configuration
├── requirements.txt            ← ForgeMind Python dependencies
├── .gitignore                  ← Repository gitignore
├── LICENSE                     ← MIT License
├── README.md                   ← Root README
├── run.bat                     ← Windows launcher
│
│   ← Sovereign AI Studio monorepo skeleton
├── apps/                       ← User-facing applications
│   └── desktop/                ← Electron + React desktop (Phase 3)
├── services/                   ← Backend services
│   └── sovereign-backend/      ← Python AI backend (Phase 4+)
├── packages/                   ← Shared packages
│   ├── contracts/              ← IPC/API type contracts (Phase 3)
│   ├── design-system/          ← UI component library (Phase 3)
│   ├── agent-manifests/        ← Agent definitions (Phase 6+)
│   ├── tool-manifests/         ← Tool definitions (Phase 7+)
│   └── shared-config/          ← Dev config presets (Phase 2 Step 8)
├── legacy/                     ← Future home for preserved legacy
│   └── forgemind/              ← RESERVED — ForgeMind NOT yet here
├── scripts/                    ← Project automation (Phase 2 Step 8+)
├── tooling/                    ← Dev-only tooling (Phase 2 Step 8+)
└── tests/                      ← Root cross-system tests
    ├── integration/            ← Cross-component integration (Phase 10+)
    ├── end-to-end/             ← Full workflow Playwright (Phase 10+)
    ├── security/               ← Security policy tests (Phase 16-17)
    └── performance/            ← Performance benchmarks (Phase 15-17)
```

---

## 4. Existing ForgeMind Root State

ForgeMind Studio occupies the repository root. This is the **active, working** implementation:

| Path | Purpose | Status |
|---|---|---|
| `main.py` | ForgeMind CLI entry point | Active Legacy |
| `src/` | ForgeMind Python modules | Active Legacy |
| `tests/` (root) | ForgeMind test suite (123 tests) | Active Legacy |
| `config/` | ForgeMind JSON configuration | Active Legacy |
| `data/` | ForgeMind data artifacts | Active Legacy |
| `checkpoints/` | ForgeMind checkpoints | Active Legacy |
| `logs/` | ForgeMind logs | Active Legacy |
| `docs/` | ForgeMind + Sovereign documentation | Documentation Active |
| `pyproject.toml` | pytest and packaging config | Active Legacy |
| `requirements.txt` | Python dependencies | Active Legacy |

---

## 5. Active Versus Reserved Directories

| Directory | Status |
|---|---|
| Repository root ForgeMind files | Active Legacy |
| `docs/` | Documentation Active |
| `apps/` | Reserved |
| `apps/desktop/` | Reserved |
| `services/` | Reserved |
| `services/sovereign-backend/` | Reserved |
| `packages/` | Reserved |
| `packages/contracts/` | Reserved |
| `packages/design-system/` | Reserved |
| `packages/agent-manifests/` | Reserved |
| `packages/tool-manifests/` | Reserved |
| `packages/shared-config/` | Reserved |
| `legacy/` | Reserved |
| `legacy/forgemind/` | Reserved (NO source) |
| `scripts/` | Reserved |
| `tooling/` | Reserved |
| `tests/` (root) | Test Boundary Reserved |
| `tests/integration/` | Test Boundary Reserved |
| `tests/end-to-end/` | Test Boundary Reserved |
| `tests/security/` | Test Boundary Reserved |
| `tests/performance/` | Test Boundary Reserved |

---

## 6. Generated-File Policy

The following must **not** be committed to the repository:

- `apps/desktop/dist/` or any Electron/Vite build output
- `services/sovereign-backend/**/__pycache__/` bytecode
- `node_modules/` at any level
- `*.egg-info/` directories
- Virtual environment directories (`.venv/`, `venv/`, `env/`)
- `build/` and `dist/` build output directories
- SQLite database files (`*.db`, `*.sqlite`)
- Log files (`*.log`, `*.jsonl`) beyond the gitkeeper
- Model files (`*.gguf`, `*.pt`, `*.safetensors`)
- Private dataset files

These patterns are already covered by the root `.gitignore`.

---

## 7. Dependency-Manifest Policy

The following must **not** be committed until their owner phase explicitly adds them:

- Root `package.json` or `pnpm-workspace.yaml` (Phase 2 Step 8 or later)
- Per-package `package.json` files (Phase 3 or later per package)
- `pyproject.toml` for new Python packages (Phase 4 or later)
- Lock files (`pnpm-lock.yaml`, `package-lock.json`, `poetry.lock`)

**Exception:** The existing root `pyproject.toml` is the ForgeMind pytest configuration
and must not be modified until an approved migration step changes it.

---

## 8. Validation Procedure

After Step 7, the following can be verified:

```bash
# Verify required directories exist
Test-Path apps/desktop, services/sovereign-backend, packages/contracts, ...

# Verify no source files in reserved directories
Get-ChildItem apps/desktop -Recurse -Include *.ts, *.tsx, *.js

# Verify ForgeMind tests still pass
python -m pytest -p no:cacheprovider

# Verify ForgeMind CLI still works
python main.py --help
python main.py --version
```

---

## 9. Current Limitations

- No workspace manager configured (pnpm, yarn, npm workspaces)
- No TypeScript project references
- No shared build tooling
- No shared lint/format rules
- No CI pipeline
- Legacy source not yet relocated to `legacy/forgemind/`
- Cross-system tests not yet implemented
- ForgeMind adapter not yet created

All of these are deferred to later approved steps.
