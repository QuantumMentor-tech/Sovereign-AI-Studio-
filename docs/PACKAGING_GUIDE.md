# ForgeMind Studio Packaging Guide

> **Status:** Step 27 prepares documentation only. No package, wheel, zip, installer, or executable is created in this step.

---

## Packaging Status

Packaging build is **not implemented in Step 27**. This guide documents what packaging would include and how to prepare.

---

## What This Guide Covers

- Files to include in a release
- Files to exclude from public distribution
- Runtime artifact warnings
- Safe pre-packaging commands
- Future packaging options

---

## What Is Not Implemented Yet

- `python setup.py` or `python -m build` packaging
- `pip install forgemind-studio` publishing
- Windows installer
- macOS app bundle
- Linux package
- Release zip archive
- GitHub Release creation
- Binary executable

These come in a future packaging step.

---

## Recommended Local Release Preparation

Run these commands before any packaging attempt:

```bash
python main.py --run-tests --smoke-tests
python main.py --health-check
python main.py --repair-plan
python main.py --release-prep
```

---

## Files Usually Included in a Release

```
src/
config/
docs/
tests/
README.md
requirements.txt
pyproject.toml
LICENSE
main.py
```

---

## Files Usually Excluded from Public Distribution

```
data/input/           # raw training data — may be private
data/processed/       # tokenizer and corpus — derived from raw data
data/shards/          # binary token shards — derived from raw data
checkpoints/          # trained weights — may encode private data
logs/                 # training logs — may contain paths/metadata
reports/diagnostics/  # exported diagnostics — generated locally
.pytest_cache/
__pycache__/
.venv/
*.pyc
```

---

## Runtime Artifacts Warning

> **Before any public distribution, review:**
> - `checkpoints/` — model weights may encode training data patterns
> - `data/input/` — raw text may be private
> - `data/processed/` — tokenizer reflects training vocabulary
> - `logs/` — may contain local paths or training metadata

Use `python main.py --release-prep` to see which runtime folders exist.

---

## Safe Pre-Packaging Commands

```bash
# 1. Verify tests pass
python main.py --run-tests --smoke-tests

# 2. Check project health
python main.py --health-check

# 3. Review repair suggestions
python main.py --repair-plan

# 4. Review release readiness
python main.py --release-prep

# 5. Review distribution safety warnings
#    (check that no private data is in included folders)
```

---

## Future Packaging Options

- `python -m build` — standard Python packaging (future step)
- `pyinstaller` — standalone executable (future step)
- Manual zip archive of source files (future step)

---

## Platform Notes

### Windows
- Virtual environment: `.venv\Scripts\activate`
- Line endings: CRLF in text files is acceptable

### macOS
- Virtual environment: `source .venv/bin/activate`
- MPS support available with PyTorch ≥ 2.0

### Linux
- Virtual environment: `source .venv/bin/activate`
- CPU fallback always supported

---

## Final Reminder

This guide is read-only documentation. No packaging is performed by reading it.
