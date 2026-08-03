# ForgeMind Studio Release Checklist

> Use this checklist before any public release or distribution.

---

## Pre-Release Safety

- [ ] All tests pass: `python main.py --run-tests --smoke-tests`
- [ ] Health check reviewed: `python main.py --health-check`
- [ ] Repair plan reviewed: `python main.py --repair-plan`
- [ ] Release prep reviewed: `python main.py --release-prep`
- [ ] No raw tracebacks appear in normal command output

---

## Documentation Checklist

- [ ] `README.md` is accurate and up to date
- [ ] `docs/COMMAND_MAP.md` reflects current CLI
- [ ] `docs/SETUP.md` has correct install instructions
- [ ] `docs/TRAINING_GUIDE.md` has correct training commands
- [ ] `docs/INFERENCE_GUIDE.md` has correct inference commands
- [ ] `docs/TROUBLESHOOTING.md` covers known issues
- [ ] `docs/PACKAGING_GUIDE.md` reviewed
- [ ] `docs/OFFLINE_USAGE.md` reviewed
- [ ] `docs/SAFETY_AND_PRIVACY.md` reviewed
- [ ] `docs/CHANGELOG.md` updated with this version's changes

---

## Config Checklist

- [ ] `config/data_config.json` is valid JSON
- [ ] `config/model_config.json` is valid JSON
- [ ] `config/train_config.json` is valid JSON
- [ ] `config/sample_config.json` is valid JSON
- [ ] All config paths are relative (no absolute machine paths)
- [ ] `pyproject.toml` version is correct
- [ ] `requirements.txt` dependencies are current

---

## Data Artifact Checklist

- [ ] `data/input/` reviewed — does it contain private data?
- [ ] `data/processed/` reviewed — should tokenizer be distributed?
- [ ] `data/shards/` reviewed — should shards be distributed?
- [ ] Decision made on which data artifacts are included in release

---

## Testing Checklist

- [ ] `python -m pytest` passes or only expected skips occur
- [ ] `python main.py --run-tests --smoke-tests` passes
- [ ] All test files exist in `tests/`
- [ ] No tests modify real project files

---

## Diagnostics Checklist

- [ ] `python main.py --dashboard` runs cleanly
- [ ] `python main.py --health-check` shows acceptable results
- [ ] Any critical health issues addressed

---

## Privacy Checklist

- [ ] No private raw text in `data/input/` if distributing to others
- [ ] No private checkpoints unless intentionally included
- [ ] No logs with private paths or sensitive metadata
- [ ] No diagnostics export files with private information
- [ ] `reports/diagnostics/` reviewed

---

## Packaging Prep Checklist

- [ ] `.gitignore` excludes runtime artifacts
- [ ] `pyproject.toml` metadata is correct
- [ ] `LICENSE` file exists
- [ ] No absolute paths in source code
- [ ] No hardcoded machine-specific paths

---

## Known Non-Release Items (Step 27)

- [ ] **Installer not created** — planned for later
- [ ] **Release zip not created** — planned for later
- [ ] **PyPI publishing not implemented** — planned for later
- [ ] **GitHub publishing not implemented** — planned for later
- [ ] **Benchmark suite not included** — planned for later
- [ ] **VRAM estimator not included** — planned for later

---

## Final Approval Checklist

- [ ] All above checklists reviewed
- [ ] Version number confirmed: `0.1.0`
- [ ] Project owner approved release
- [ ] Release notes drafted
