# legacy/forgemind/

> **Purpose:** Future controlled migration destination for ForgeMind Studio and NanoText-Core
> **Status:** Reserved — ForgeMind source has NOT been moved here
> **Owner Phase:** Phase 15 (Model Lab Integration) or later

---

## IMPORTANT: ForgeMind Studio Is NOT In This Directory

**ForgeMind Studio has not been moved into this directory.**

The active ForgeMind Studio source code remains at the repository root:

```
repository-root/
├── main.py              ← Active ForgeMind entry point
├── src/                 ← Active ForgeMind modules
├── tests/               ← Active ForgeMind tests
├── config/              ← Active ForgeMind configuration
├── data/                ← ForgeMind data directory
├── checkpoints/         ← ForgeMind checkpoints
├── logs/                ← ForgeMind logs
└── docs/                ← ForgeMind documentation
```

This directory is a **reserved placeholder only**.

---

## Why ForgeMind Is Not Here Yet

Moving ForgeMind into `legacy/forgemind/` requires:

1. A ForgeMind Compatibility Adapter that wraps ForgeMind modules (planned for Phase 15)
2. Import-path protection so existing `import src.model` style imports still work
3. CLI compatibility validation with golden output tests
4. Artifact validation (tokenizer, shard, checkpoint round-trip tests)
5. Complete ForgeMind test suite passing from the new location
6. A dedicated approved migration step with rollback tested
7. Project-owner written approval

**None of these conditions are yet met. Moving ForgeMind now would break imports,
CLI commands, and the test suite.**

---

## Future Contents (After Approved Migration)

When migration is complete, this directory will contain:

```
legacy/forgemind/
├── main.py              ← ForgeMind CLI entry point (migrated)
├── src/                 ← ForgeMind source modules (migrated)
│   ├── model.py         ← NanoText-Core transformer
│   ├── train.py         ← Training loop
│   ├── inference.py     ← Local inference
│   ├── checkpoint.py    ← Checkpoint save/load
│   ├── diagnostics.py   ← Diagnostics and health checks
│   └── ...              ← All other ForgeMind modules
├── tests/               ← ForgeMind tests (migrated)
├── config/              ← ForgeMind configuration (migrated)
└── docs/                ← ForgeMind documentation (migrated)
```

## Compatibility Baseline

The baseline for ForgeMind compatibility is:
- Tag: `forgemind-legacy-v0.1.0`
- Commit: `d7bfc4b072f1a2d5315bb0cffbf49e12514cb5e8`

All migration work must compare against this baseline.

## Reference Documents

- [`docs/legacy/FORGEMIND_BASELINE_FREEZE.md`](../../docs/legacy/FORGEMIND_BASELINE_FREEZE.md)
- [`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](../../docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md)
- [`docs/sovereign/migration/LEGACY_TO_TARGET_COMPONENT_MAP.md`](../../docs/sovereign/migration/LEGACY_TO_TARGET_COMPONENT_MAP.md)
