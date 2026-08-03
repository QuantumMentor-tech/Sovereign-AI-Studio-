# Legacy Root Transition Policy

> **Status:** Phase 2 Step 7 — Policy documented, transition not yet started

---

## 1. Current Root State

ForgeMind Studio occupies the repository root. The following active source is at the root:

```
main.py          ← ForgeMind CLI entry point
src/             ← ForgeMind Python modules (19 modules)
tests/           ← ForgeMind test suite (123 tests, 103 passing)
config/          ← ForgeMind JSON configuration (4 files)
data/            ← ForgeMind data directory
checkpoints/     ← ForgeMind checkpoint directory
logs/            ← ForgeMind logs directory
pyproject.toml   ← pytest configuration
requirements.txt ← Python dependencies
```

This is the intentional state. ForgeMind is a working, tested system that must remain
operational throughout Sovereign AI Studio development.

---

## 2. Why ForgeMind Is Not Moved in Phase 2 Step 7

Moving ForgeMind from the repository root is a complex, high-risk migration operation that
requires extensive preparation. Doing it in Step 7 would:

1. **Break Python imports** — `from src.model import LocalForgeSLM` and all similar imports
   throughout the codebase would fail immediately
2. **Break the ForgeMind CLI** — `python main.py --mode train` depends on the current path structure
3. **Break existing tests** — 103 passing tests rely on the current path resolution
4. **Break configuration paths** — All relative paths in `config/` would need updating
5. **Break artifact paths** — `data/`, `checkpoints/`, `logs/` relative path resolution changes

The migration also requires a compatibility harness, import-path protection, CLI validation
tests, artifact validation, and a tested rollback procedure — none of which exist yet.

**Moving ForgeMind without these protections would create an unrecoverable state.**

---

## 3. Reserved Future Location

`legacy/forgemind/` is the approved future home for ForgeMind Studio source after a
controlled migration.

**This directory currently contains only a README placeholder.**
**No ForgeMind source has been copied, moved, or linked into it.**

---

## 4. No-Duplication Rule

There must be **only one active ForgeMind codebase** at any time.

- Do not copy ForgeMind source into `legacy/forgemind/`
- Do not create symbolic links from `legacy/forgemind/` to the root
- Do not create filesystem junctions
- Do not create partial copies of ForgeMind modules

A dual ForgeMind codebase would create conflicting imports, diverging behavior, and
impossible-to-test state. It is explicitly prohibited.

---

## 5. Import Compatibility Requirements

Before ForgeMind can be moved, the following must be verified:

- All existing `from src.model import ...` style imports continue to work from the new location
- Import aliases or path manipulation is in place where needed
- The Python import system resolves modules correctly from the new path
- No `__init__.py` assumptions are broken

---

## 6. CLI Compatibility Requirements

Before ForgeMind can be moved, the following must be verified:

- `python main.py --help` works and returns the expected output
- All 30 CLI commands work from the new location
- Golden output snapshot tests pass for every command
- Exit codes match the documented contract

---

## 7. Configuration Compatibility Requirements

Before ForgeMind can be moved:

- All relative paths in `config/*.json` resolve correctly from the new location
- `src/paths.py:PROJECT_ROOT` resolves correctly from the new main.py location
- No hardcoded absolute paths are present

---

## 8. Data and Artifact Protection

During the transition:
- `data/input/`, `data/processed/`, `data/shards/` remain at their current paths until explicitly moved
- `checkpoints/` remains at its current path
- `logs/` remains at its current path
- No artifact is overwritten during the move

---

## 9. Required Compatibility Harness

Before the move, these must exist and pass:

1. **Golden CLI output tests** — snapshot of every command's output and exit code
2. **Import compatibility tests** — verify all `from src.*` imports still work
3. **Config path tests** — verify `PROJECT_ROOT` resolves correctly from new location
4. **Artifact path tests** — verify data, checkpoint, and log paths resolve correctly
5. **Full ForgeMind test suite passing from new location** (all 103 currently-passing tests)

---

## 10. Required Migration Evidence

The move requires a formal evidence package:
- Source commit before move
- Target commit after move
- All compatibility tests passing
- Golden output comparison report
- Security review
- Rollback test confirmation
- Project-owner written approval

---

## 11. Rollback Requirement

The move must be reversible:
- Previous location accessible via Git reference
- Artifacts preserved at original paths
- Git rollback restores full ForgeMind functionality
- Rollback must be tested before the move is declared complete

---

## 12. Future Move Approval Process

The actual move of ForgeMind source into `legacy/forgemind/` requires:

1. All compatibility harness requirements above are met and verified
2. A dedicated approved implementation step is created in the roadmap
3. The move is approved by the project owner
4. A decision ledger entry (SOV-DEC-xxx) records the approval
5. The compatibility contract is updated with new path references

**No developer or AI coding agent may move ForgeMind source merely to make the
directory tree look cleaner or more organized. This is a formal migration step, not
a cosmetic improvement.**

---

## 13. Expected Migration Wave

According to the migration roadmap (`MASTER_MIGRATION_ROADMAP.md`), ForgeMind relocation
is part of **Wave 2 (Repository Governance Foundation)** or could extend to
**Wave 13 (Full Model Lab Integration)** depending on the approach chosen.

The timing is confirmed in Phase 2 with the project owner after the compatibility
harness is established.
