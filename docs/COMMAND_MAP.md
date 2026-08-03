# ForgeMind Studio Command Map

> **Reference:** Every available CLI command and its purpose.

---

## Overview

All commands are run from inside the `ForgeMind-Studio/` folder.  
Use `python main.py --help` to see all options.

---

## Basic Commands

| Command | Purpose |
|---|---|
| `python main.py` | Default boot — show status |
| `python main.py --help` | Show all available commands |
| `python main.py --status` | Full project readiness report |
| `python main.py --version` | Show version and engine name |
| `python main.py --device` | Show compute device (CPU/CUDA/MPS) |
| `python main.py --seed 1337` | Set global random seed |

---

## Data Pipeline Commands

| Command | Purpose |
|---|---|
| `python main.py --mode prepare-data` | Run full Phase 2 data pipeline |

---

## Model Check Commands

| Command | Purpose |
|---|---|
| `python main.py --check-config` | Verify all config files |
| `python main.py --check-model` | Validate model config |
| `python main.py --check-attention` | Run attention smoke test |
| `python main.py --check-blocks` | Run MLP/Transformer block tests |
| `python main.py --check-full-model` | Run full LocalForgeSLM forward pass |

---

## Training Commands

| Command | Purpose |
|---|---|
| `python main.py --check-training-setup` | Validate training readiness |
| `python main.py --check-validation` | Validation readiness check (no training) |
| `python main.py --mode train --train-iters 2` | Run 2 training iterations |
| `python main.py --mode train` | Full training run |
| `python main.py --resume-training --train-iters 100` | Resume to iteration 100 |

---

## Checkpoint Commands

| Command | Purpose |
|---|---|
| `python main.py --check-checkpoints` | Validate checkpoint config |

---

## Inference Commands

| Command | Purpose |
|---|---|
| `python main.py --check-inference` | Inference setup check (no generation) |
| `python main.py --generate` | One-shot sampled generation |
| `python main.py --interactive` | Local interactive prompt mode |
| `python main.py --mode sample` | Config-driven generation |

---

## Diagnostics Commands

| Command | Purpose |
|---|---|
| `python main.py --dashboard` | Unified project dashboard |
| `python main.py --mode diagnostics` | Same as `--dashboard` |
| `python main.py --health-check` | Deep read-only health checks |
| `python main.py --repair-plan` | Safe repair suggestions |
| `python main.py --export-diagnostics` | Export all reports |
| `python main.py --export-diagnostics --export-format json` | JSON only |
| `python main.py --export-diagnostics --export-format markdown` | Markdown only |

---

## Testing Commands

| Command | Purpose |
|---|---|
| `python main.py --run-tests` | Run full pytest suite |
| `python main.py --run-tests --smoke-tests` | Run smoke tests only |
| `python main.py --run-tests --smoke-tests --test-verbose` | Verbose smoke tests |
| `python -m pytest` | Run all tests directly |
| `python -m src.test_runner` | Test runner module |
| `python -m src.test_runner --smoke` | Smoke tests via module |

---

## Release Prep Commands

| Command | Purpose |
|---|---|
| `python main.py --release-prep` | Read-only release preparation check |
| `python -m src.release_prep` | Release prep via module |

---

## Debugging Commands

| Command | Purpose |
|---|---|
| `python main.py --debug --health-check` | Health check with full traceback |
| `python main.py --debug --mode train --train-iters 2` | Training with traceback |

---

## Command Safety Rules

1. **Run one primary action at a time.** `--dashboard --health-check` will fail.
2. `--check-inference` does **not** generate text — it is a setup check.
3. `--generate` generates text once and exits.
4. `--interactive` requires a real interactive terminal (not piped stdin).
5. `--mode train` modifies checkpoints and logs.
6. Diagnostics export writes only to `reports/diagnostics/`.
7. `--release-prep` is always read-only.
8. Use `--debug` only for developer-level troubleshooting.
