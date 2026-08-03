# Python and AI Dependency Policy

> **Status:** Defined — Phase 2 Step 11
> **Implementation:** Python project and lockfile created in Phase 2 Step 12 and later phases

---

## 1. Purpose

This document defines how Python, AI-runtime, and model-library dependencies are declared,
versioned, maintained, and governed for the Sovereign AI Studio Python backend and the ForgeMind
Model Lab integration.

---

## 2. Dependency Management Tool

**Approved:** uv
**Project metadata standard:** PEP 621 (`pyproject.toml`)
**Lockfile:** `uv.lock`

No Python project manifest or lockfile exists for the Sovereign backend in Step 11.
ForgeMind's existing `requirements.txt` and `pyproject.toml` remain unchanged and authoritative.

---

## 3. Python Version Policy

- Sovereign backend minimum: `>=3.10` (aligned with ForgeMind baseline).
- Record one exact preferred CPython patch version for reproducibility (selected in Step 12).
- Avoid claiming compatibility with Python versions not tested.
- Do not silently assume the developer's system Python satisfies the requirement.

---

## 4. Version Specifier Rules

**Direct dependencies only:**
- Declare only direct dependencies in `pyproject.toml`.
- Do not include transitive dependencies unless a specific version is required for compatibility or security.

**Range policy:**
- Use PEP 440-compatible specifiers.
- Avoid unnecessarily broad ranges.
- Set upper bounds when a package has a documented history of breaking API changes.
- Avoid exact pins (`==1.2.3`) in project metadata unless required; record exact resolution in the lockfile.

**Examples:**
- `fastapi>=0.100.0` — reasonable minimum
- `pydantic>=2.0.0,<3.0.0` — upper bound appropriate for v2-era breaking change history
- Exact resolution committed to `uv.lock`

---

## 5. Dependency Groups

Future `pyproject.toml` will use named dependency groups. Provisional group names:

| Group | Purpose | Default install |
|---|---|---|
| (base) | Production runtime — FastAPI, Pydantic, SQLite driver, base utilities | Yes |
| `dev` | Development tools — linters, formatters, type checkers, build | No |
| `test` | Test framework and fixtures | No |
| `lint` | Linting tools | No |
| `typecheck` | Static type-checking tools | No |
| `docs` | Documentation generation | No |
| `security` | Security scanning tools | No |
| `local-inference` | Local model runtime adapters | No |
| `pytorch` | PyTorch and related libraries | No |
| `cuda` | CUDA-specific runtime variants | No |
| `apple-silicon` | Apple Silicon MPS support | No |
| `embeddings` | Embedding model libraries | No |
| `reranking` | Reranking model libraries | No |
| `media` | Optional media-processing libraries | No |
| `ocr` | Optional OCR libraries | No |
| `providers` | Optional external provider SDK libraries | No |
| `model-lab` | ForgeMind Model Lab integration utilities | No |

Group names are provisional. Confirmed during the owning implementation phase or Step 12.

---

## 6. AI and Model-Runtime Dependency Rules

| Rule | Reason |
|---|---|
| AI runtimes not in the default installation | Core install stays small; optional for users without GPU/large storage |
| Use optional dependency groups or runtime adapters | Allows capability detection at runtime |
| Keep runtime-specific code behind interfaces | Enables adapter substitution |
| Detect capability before activation | Provide clear unsupported-state error rather than import failure |
| Do not import optional packages at application startup | Avoids startup failure on machines without the optional runtime |
| Do not download models during dependency installation | Models are assets, not packages |
| Do not bundle models in the core dependency graph | Separates application from data |
| Document GPU, driver, and architecture requirements | Users must know what hardware is required |
| Test CPU fallback where promised | CPU-only behavior must not break |
| Avoid multiple competing libraries for the same runtime | Creates version conflict risk |
| Protect ForgeMind's existing PyTorch behavior | Compatibility contract binding |

---

## 7. PyTorch Handling

PyTorch requires special handling:

- **ForgeMind:** `torch>=2.2.0` declared in `requirements.txt`. Hardware-specific install documented. This remains unchanged.
- **Sovereign backend:** Will use a separate optional group (`pytorch`, `cuda`, `apple-silicon`).
- PyTorch version selection for the Sovereign backend requires:
  - Platform compatibility review (CUDA version, MPS version, CPU)
  - Wheel availability check for all supported platforms
  - Compatibility check with llama.cpp-compatible or other local inference runtimes
  - ForgeMind compatibility review (no breaking changes for legacy Model Lab use)

---

## 8. Provider SDK Policy

Provider SDKs (OpenAI, Anthropic, Gemini, etc.) must:
- Live in a `providers` optional group or per-provider optional group.
- Not be imported by agents directly — use the provider adapter layer.
- Not be imported at application startup.
- Not be imported by the renderer.
- Not enable the provider automatically when installed.
- Be removable without affecting local-only mode.

No provider SDK is added in Step 11.

---

## 9. Environment Markers

Use PEP 508 environment markers for platform-specific or version-specific packages:

```toml
[project.optional-dependencies]
cuda = ["torch>=2.2.0 ; sys_platform != 'darwin'"]
apple-silicon = ["torch>=2.2.0 ; sys_platform == 'darwin' and platform_machine == 'arm64'"]
```

Do not use marker complexity to conceal unsupported combinations. Unsupported combinations should
fail at install time with a clear message, not silently install an unusable package.

---

## 10. Direct URLs and Git Sources

**Prohibited by default.** Same restrictions as the Node Git dependency policy:
- Written justification required
- Immutable commit reference required
- License review required
- Provenance review required
- Removal plan required

---

## 11. Editable Installs

Editable installs (`pip install -e .`) are allowed for owned workspace packages during development.
Do not use editable installs for third-party packages.

---

## 12. Legacy ForgeMind Dependency Rules

ForgeMind's `requirements.txt` and `pyproject.toml` are governed by the compatibility contract.

- Do not add dependencies to ForgeMind's `requirements.txt` without migration approval.
- Do not upgrade ForgeMind dependencies without compatibility testing.
- Do not remove ForgeMind dependencies without verifying no code path uses them.
- Do not copy ForgeMind dependencies into the Sovereign backend manifest — the Sovereign backend has its own dependency scope.

ForgeMind dependency migration (if ever required) follows the compatibility contract process:
[`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](../../../legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md)
