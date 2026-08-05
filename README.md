# ForgeMind Studio
### Offline Small Language Model Training Toolkit

ForgeMind Studio is a local developer toolkit for preparing text data, training a small Transformer decoder model from scratch, saving checkpoints, and generating text — all running fully offline on your own machine.

---

## Offline-First Promise

ForgeMind Studio is designed to work entirely on your local hardware.

- No cloud APIs
- No hosted model calls
- No telemetry or usage tracking
- No remote inference
- No pretrained model download required in the core workflow

Everything runs on your machine.

---

## What This Project Will Do

Once all phases are complete, ForgeMind Studio will allow you to:

- Clean and prepare raw `.txt` datasets for training
- Train a custom BPE tokenizer on your own text data
- Convert processed text into `.bin` token shards
- Build a Transformer decoder model from scratch using PyTorch
- Train the model locally with configurable hyperparameters
- Save and resume from checkpoints
- Run local inference and generate text from a prompt
- Display a clean, interactive terminal UI powered by Rich

---

## What This Project Is Not

To set accurate expectations:

- Not a ChatGPT replacement
- Not a massive LLM trainer
- Not a cloud AI wrapper
- Not designed for billion-parameter model training
- Not guaranteed to produce high-quality answers from small datasets

This is an educational, local-first toolkit. Results depend entirely on your data quality, model size, and training duration.

---

## Project Status

| Field         | Value                                             |
|---------------|---------------------------------------------------|
| Current Step  | Phase 6, Step 21                                  |
| Status        | Unified Control Dashboard active                  |
| Deep diag.    | Not yet implemented                               |

---

## Phase 6 — Diagnostics Status — COMPLETE ✅

| Step | Name | Status |
|------|------|--------|
| Step 21 | Unified Control Dashboard | ✅ Complete |
| Step 22 | Deep Health Checks | ✅ Complete |
| Step 23 | Safe Repair Suggestions | ✅ Complete |
| Step 24 | Diagnostics Export and Phase 6 Polish | ✅ Complete |

**Phase 6 is complete.**

### Diagnostics commands

```bash
python main.py --dashboard                            # shallow dashboard
python main.py --health-check                         # deep health checks
python main.py --repair-plan                          # safe repair suggestions
python main.py --export-diagnostics                   # export all reports
python main.py --export-diagnostics --export-format json      # JSON only
python main.py --export-diagnostics --export-format markdown  # Markdown only
python main.py --export-diagnostics --export-format all       # both formats

python -m src.diagnostics                             # dashboard
python -m src.diagnostics --health
python -m src.diagnostics --repair-plan
python -m src.diagnostics --export
python -m src.diagnostics --export --export-format json
python -m src.diagnostics --export --export-format markdown
```

### Export output

Reports are written to `reports/diagnostics/` and include:

| Report | Contents |
|---|---|
| `forgemind_dashboard_*.json/.md` | Folder/config/artifact/module status |
| `forgemind_health_*.json/.md` | All deep health check results |
| `forgemind_repair_plan_*.json/.md` | All repair suggestions |

> **Note:** Reports are local files only. They do not include raw model weights, checkpoint tensors, binary shard contents, or raw dataset text. Export does not train, generate text, or repair files.

### Diagnostics commands

```bash
python main.py --dashboard           # shallow dashboard (Step 21)
python main.py --health-check        # deep health checks (Step 22)
python main.py --repair-plan         # safe repair suggestions (Step 23)
python main.py --mode diagnostics    # shallow dashboard

python -m src.diagnostics            # shallow dashboard
python -m src.diagnostics --dashboard
python -m src.diagnostics --health
python -m src.diagnostics --repair-plan
```

### What the repair plan provides

- Issue title and description
- Why each issue matters to the pipeline
- Recommended safe command (text only — not executed)
- Manual fix steps
- Prerequisites before applying the fix
- Risk level (`low`, `medium`, `high`)
- Safety note
- Suggestions grouped by category (config, tokenizer, shards, checkpoint, etc.)
- Priority-sorted order

> **Note:** The repair plan is read-only. It does not edit configs, regenerate data, train, delete files, save checkpoints, or execute any shell commands.

### Deep health check commands

```bash
python main.py --dashboard           # shallow dashboard (Step 21)
python main.py --health-check        # deep health checks (Step 22)
python main.py --mode diagnostics    # shallow dashboard

python -m src.diagnostics            # shallow dashboard
python -m src.diagnostics --dashboard # shallow dashboard
python -m src.diagnostics --health   # deep health checks
```

### What deep health checks inspect

- JSON validity and required fields for all 4 config files
- Cross-config consistency (vocab_size, n_embd/n_head, paths, sampling values)
- Tokenizer file loading, special tokens, encode/decode smoke test
- Shard metadata fields, token counts, dtype, block_size alignment
- Binary shard file sizes, dtype consistency, memmap readability, token ID range
- Checkpoint `.pt` payload structure, required fields, model config comparison
- Training log JSONL validity, record type counts
- Inference readiness (checkpoint path, tokenizer path, prompt, sampling values)

> **Note:** Deep health checks are read-only. They do not repair files, regenerate data, train, validate, generate text, save checkpoints, or run benchmarks.

### Dashboard commands

```bash
python main.py --dashboard
python main.py --mode diagnostics
python -m src.diagnostics
```

### What the dashboard shows

- Core folder presence
- Config file presence and JSON validity
- Data and tokenizer artifacts (corpus, tokenizer.json, train.bin, val.bin, meta.json)
- Model architecture module importability
- Training engine importability
- Checkpoint files (latest.pt, best.pt, safetensors)
- Training log (logs/train_log.jsonl)
- Inference command importability + sample_config.json preview
- Available CLI commands
- Recommended next actions

> **Note:** Step 21 is read-only. It does not train, validate, generate text, repair files, run benchmarks, or modify any project artifacts.

> **Next:** Deeper diagnostics, automatic repair suggestions, tests, benchmarks, and health scoring are implemented in later Phase 6 steps.

---

## Phase 4 — Training Engine — COMPLETE ✅

| Step | Name | Status |
|------|------|--------|
| Step 13 | Training setup | ✅ Complete |
| Step 14 | Training loop | ✅ Complete |
| Step 15 | Validation loop | ✅ Complete |
| Step 16 | Checkpoint saving and resume | ✅ Complete |

## Phase 5 — Inference Status

| Step | Name | Status |
|------|------|--------|
| Step 17 | Inference setup and checkpoint loading | ✅ Complete |
| Step 18 | Basic greedy autoregressive generation | ✅ Complete |
| Step 19 | Sampling controls (temperature, top-k, top-p, rep penalty) | ✅ Complete |
| Step 20 | Streaming output and interactive prompt mode | ✅ Complete |

**Phase 5 is complete.**

### Active inference features (Steps 17–20)

- Load and validate `config/sample_config.json`
- Load the custom BPE tokenizer
- Build `LocalForgeSLM`, load `.pt` or `.safetensors` checkpoint
- Encode prompt, crop context
- Forward logits check
- Greedy generation (`--greedy`)
- Temperature, top-k, top-p, repetition penalty sampling
- **Streaming token-by-token output**
- **Typewriter delay control**
- **Interactive local prompt loop** with `/help`, `/clear`, `/exit`

### Inference commands

```bash
python main.py --check-inference          # setup check, no generation
python main.py --generate                 # one-shot sampled generation
python main.py --interactive              # start interactive prompt mode
python main.py --mode sample              # respects sample_config.interactive_mode

python -m src.inference --check           # setup check
python -m src.inference --generate        # one-shot sampled generation
python -m src.inference --interactive     # interactive mode
python -m src.inference --sample-mode     # config-driven mode
python -m src.inference --greedy          # original greedy generation
python -m src.inference                   # config-driven mode (default)
```

### Config controls

All generation and streaming settings are in `config/sample_config.json`:

| Field | Default | Description |
|---|---|---|
| `interactive_mode` | `true` | Start interactive loop when using `--mode sample` |
| `stream_output` | `true` | Print tokens as they are generated |
| `typewriter_delay_seconds` | `0.0` | Delay between token output chunks |
| `temperature` | `0.8` | Sampling temperature |
| `top_k` | `50` | Top-k candidate filter |
| `top_p` | `0.9` | Nucleus probability threshold |
| `repetition_penalty` | `1.0` | Repetition penalty (1.0 = off) |

> **Note:** Step 20 interactive mode is not chat with memory. Each prompt is standalone. Conversation history, memory, personas, and prompt templates are not implemented yet.

### Active inference features (Steps 17–19)

- Load and validate `config/sample_config.json`
- Load the custom BPE tokenizer
- Build `LocalForgeSLM`, load `.pt` or `.safetensors` checkpoint
- Encode prompt, crop context
- Forward logits check
- Greedy generation (`--greedy`)
- **Temperature scaling**
- **Top-k filtering**
- **Top-p nucleus filtering**
- **Repetition penalty**
- **Multinomial sampling via `torch.multinomial`**
- Random seed control for repeatable generation

### Inference commands

```bash
python main.py --check-inference          # setup check, no generation
python main.py --generate                 # sampled generation
python main.py --mode sample              # sampled generation

python -m src.inference --check           # setup check
python -m src.inference --generate        # sampled generation
python -m src.inference --greedy          # original greedy generation
python -m src.inference                   # sampled generation (default)
```

### Sampling config

All sampling settings are in `config/sample_config.json`:

| Field | Default | Description |
|---|---|---|
| `temperature` | `0.8` | Logit scaling — lower = more focused |
| `top_k` | `50` | Keep only top-K candidates (`null` = disabled) |
| `top_p` | `0.9` | Nucleus probability threshold |
| `repetition_penalty` | `1.0` | Penalty for repeated tokens (1.0 = off) |
| `max_new_tokens` | `120` | Maximum tokens to generate |
| `random_seed` | `1337` | Seed for reproducibility |

> **Warning:** Step 19 does not implement streaming output, typewriter output, interactive prompt mode, or chat mode. Those are added in later steps.

> **Quality note:** Higher temperature and wider top-p/top-k make output more varied but may reduce coherence. Lower temperature and smaller top-k make output more focused but can become repetitive.

Phase 4 is complete. The model can train, validate, save checkpoints, and resume locally.

### Active training features

- Memmap train and validation batch loading
- Forward pass, backward pass, gradient clipping
- Gradient accumulation, AdamW optimizer
- Cosine LR schedule with linear warmup
- AMP-safe forward pass (CUDA `torch.autocast`)
- Periodic validation loss, overfitting warnings
- Latest checkpoint saved after each validation / final iteration
- Best checkpoint saved when validation loss improves
- Optional model-only safetensors export
- Resume training from saved checkpoint
- JSONL log: train + validation + checkpoint records in `logs/train_log.jsonl`

### Commands

```bash
# Readiness checks
python main.py --check-training-setup
python main.py --check-validation
python main.py --check-checkpoints

# Smoke run (2 iterations + checkpoint)
python main.py --mode train --train-iters 2

# Full training
python main.py --mode train

# Resume training
python main.py --resume-training --train-iters 100

# Direct module commands
python -m src.checkpoint
python -m src.train --resume-check
python -m src.train --max-iters 2
python -m src.train --max-iters 4 --resume
python -m src.train
```

### Checkpoint files

| File | Contents | Use for |
|---|---|---|
| `checkpoints/latest.pt` | Model + optimizer + scaler + metadata | Resume training |
| `checkpoints/best.pt` | Model + optimizer + scaler + metadata | Best val loss checkpoint |
| `checkpoints/latest.safetensors` | Model weights only (optional) | Model export |
| `checkpoints/best.safetensors` | Model weights only (optional) | Model export |

> **Note:** Only `.pt` files can resume full training. Safetensors files are model-weight exports only — they do not contain optimizer state.

> **Next:** Inference sampling begins in Phase 5.

---

## Hardware Notes

- A CUDA-capable GPU is helpful but entirely optional
- Apple Silicon MPS support may be added in a future step
- CPU fallback is fully supported — small models can train on CPU
- This toolkit targets small models that fit on consumer hardware

> **PyTorch Install Note:** PyTorch installation varies by OS and hardware (CPU, CUDA, MPS). Visit [https://pytorch.org/get-started/locally/](https://pytorch.org/get-started/locally/) for the correct install command for your system. The `requirements.txt` lists `torch>=2.2.0` but you may need to install it separately with the right CUDA/CPU flags.

---

## Quickstart

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

**Windows:**
```cmd
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the starter app

```bash
python main.py
```

---

## Configuration Files

ForgeMind Studio uses four JSON config files inside the `config/` folder. These control every major subsystem.

| File | Controls |
|---|---|
| `config/data_config.json` | Dataset paths, tokenizer settings, train/validation split ratio, and binary shard output paths |
| `config/model_config.json` | Transformer architecture size, attention backend, embedding dimensions, context length, and parameter safety range |
| `config/train_config.json` | Optimizer settings, learning rate schedule, gradient accumulation, validation intervals, checkpoints, and logs |
| `config/sample_config.json` | Local text generation settings, checkpoint path, prompt, top-k, top-p, temperature, and streaming |

> **Warning:** These JSON files must remain valid JSON. Do not add comments (`//` or `/* */`) or trailing commas inside them. Invalid JSON will cause config loading to fail.

> **Warning:** The default model is intentionally small for local experimentation. Increasing `n_embd`, `n_layer`, or `n_head` in `model_config.json` will raise memory usage quickly. Make changes carefully and keep `n_embd` divisible by `n_head`.

---

## Folder Structure

```
ForgeMind-Studio/
├── README.md
├── LICENSE
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── main.py
├── config/
│   ├── data_config.json
│   ├── model_config.json
│   ├── train_config.json
│   └── sample_config.json
├── data/
│   ├── input/
│   │   └── sample.txt
│   ├── processed/
│   │   └── .gitkeep
│   └── shards/
│       └── .gitkeep
├── checkpoints/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── console.py
│   ├── config_loader.py
│   ├── device.py
│   ├── errors.py
│   ├── seed.py
│   └── paths.py
├── tests/
│   └── .gitkeep
└── docs/
    ├── SETUP.md
    ├── TRAINING_GUIDE.md
    ├── INFERENCE_GUIDE.md
    └── TROUBLESHOOTING.md
```

## Shared Utility Layer

Phase 1, Step 3 upgrades the `src/` package with a full set of shared utilities that all future phases will rely on.

| Module | Provides |
|---|---|
| `src/console.py` | Rich console helpers — banner, success/warning/error/info panels, config tables, status tables, step announcements |
| `src/errors.py` | Exception hierarchy — `ForgeMindError`, `ConfigError`, `PathError`, `DeviceError`, `ValidationError`, and reserved future exceptions |
| `src/paths.py` | Centralized path constants for all project directories and config files; helpers to create directories and check file existence |
| `src/config_loader.py` | JSON config loader with clean `ConfigError` on failure; named loaders for all four configs; basic cross-config consistency checker |
| `src/device.py` | Safe CUDA / MPS / CPU detection without crashing on machines where PyTorch is absent |
| `src/seed.py` | One-call global seed setter for Python `random`, NumPy, and PyTorch with graceful skip when libraries are missing |

Running `python main.py` currently checks project readiness — it does not start training, tokenization, or inference.

> **Note:** Training, tokenizer preparation, model architecture, inference, and diagnostics are added in later phases. Do not expect those features yet.

---

## Basic CLI Boot

Phase 1, Step 4 adds a full CLI argument parser to `main.py`. All commands below work now.

```bash
# Default boot — shows full status report
python main.py

# Show version table
python main.py --version

# Full project readiness report
python main.py --status

# Verify config files and consistency
python main.py --check-config

# Show compute device (CUDA / MPS / CPU)
python main.py --device

# Set global random seed
python main.py --seed 1337

# Placeholder modes — Coming Soon panels only
python main.py --mode prepare-data
python main.py --mode train
python main.py --mode sample
python main.py --mode diagnostics

# Enable full traceback output on errors
python main.py --debug
```

These commands currently verify the project foundation and display status information. They do not start real training, tokenization, or inference.

| Mode | Implemented | Available in |
|---|---|---|
| `prepare-data` | ✅ Step 5 — text cleaning only | Phase 2, Step 5 |
| `train` | No — Coming Soon | Phase 4 |
| `sample` | No — Coming Soon | Phase 5 |
| `diagnostics` | No — Coming Soon | Phase 6 |

> **Note:** If a mode says "Coming Soon," that is expected at this stage. Do not treat it as a bug. Real functionality for each mode will be wired in during the corresponding phase.

---

## Phase 2 Data Pipeline Status

**Current active data features:**
- Phase 2, Step 5: Text Discovery and Cleaning
- Phase 2, Step 6: Custom BPE Tokenizer Training
- Phase 2, Step 7: Binary Token Shard Generation
- Phase 2, Step 8: Memmap Batch Loading

Raw `.txt` files go inside `data/input/`. Running the pipeline produces:

| Step | Output files |
|---|---|
| Text cleaning (Step 5) | `data/processed/corpus_clean.txt`, `data/processed/cleaning_report.json` |
| Tokenizer training (Step 6) | `data/processed/tokenizer.json`, `data/processed/tokenizer_report.json` |
| Shard generation (Step 7) | `data/shards/train.bin`, `data/shards/val.bin`, `data/shards/meta.json`, `data/shards/shard_report.json` |
| Dataset loader (Step 8) | Validates shard files, loads train/val batches, confirms shapes and dtype |

Run the full data preparation pipeline:

```bash
python main.py --mode prepare-data
```

Run the dataset loader smoke test directly:

```bash
python -m src.dataset
```

The dataset loader uses NumPy memmap so future training can read token batches from disk without loading the entire shard into RAM.

> **Warning:** At this stage, the data pipeline is complete, but model architecture and training are not implemented yet. Phase 3 builds the model and Phase 4 builds the training loop.

> **Dataset permission note:** Only place text files in `data/input/` that you own, created yourself, or have permission to use for training experiments.

---

## Phase 3 Model Architecture Status

**Current active model features:**
- Phase 3, Step 9: Config Dataclass and Parameter Counter
- Phase 3, Step 10: Causal Self-Attention
- Phase 3, Step 11: Transformer Blocks
- Phase 3, Step 12: Forward Pass and Loss Calculation

`src/model.py` now contains the complete decoder-only Transformer:

| Class | Purpose |
|---|---|
| `LocalForgeConfig` | Typed, validated model configuration |
| `CausalSelfAttention` | Multi-head causal attention (SDPA / manual) |
| `MLP` | Position-wise feed-forward: `Linear → GELU → Linear → Dropout` |
| `TransformerBlock` | Pre-LN decoder block: Attention + MLP + residuals |
| `LocalForgeSLM` | Full language model: embeddings → blocks → LayerNorm → logits |

The full model receives token IDs with shape `[B, T]` and returns logits with shape `[B, T, vocab_size]`. If targets are provided, it also returns a scalar cross-entropy loss.

```bash
python main.py --check-model         # config + parameter summary
python main.py --check-attention     # attention smoke test
python main.py --check-blocks        # MLP + block smoke tests
python main.py --check-full-model    # full model forward + loss
python -m src.model                  # all of the above
```

> **Warning:** This step completes the model architecture only. Training, checkpoint saving, and inference sampling are added in later phases.

---

## Future Roadmap

| Phase | Description                                           |
|-------|-------------------------------------------------------|
| 1     | Workspace, Config System, Terminal UI                 |
| 2     | Custom BPE Tokenizer and Data Pipeline                |
| 3     | Scratch Transformer Decoder Model                     |
| 4     | Training Engine, Validation, and Checkpoints          |
| 5     | Local Inference and Autoregressive Generation         |
| 6     | Unified Control Dashboard and Diagnostics             |
| 7     | Testing, Hardening, and Release Prep                  |

---

## Safety Note

ForgeMind Studio is an educational, local-first project. All training happens on your machine using data you provide. Please train only on text datasets you have the legal right to use. Do not include copyrighted books, scraped private data, or sensitive personal information in your training corpus.


---

## Phase 7 — Testing Status

| Step | Name | Status |
|------|------|--------|
| Step 25 | Testing Foundation and Core Smoke Tests | ✅ Complete |

### Test commands

```bash
python -m pytest
python -m pytest -v
python -m src.test_runner
python -m src.test_runner --smoke
python main.py --run-tests
python main.py --run-tests --smoke-tests
```

> Tests never train, generate text, modify real files, or require GPU.
> Artifact-dependent tests skip automatically on a fresh clone.


---

## Phase 7 — Hardening Status

| Step | Name | Status |
|------|------|--------|
| Step 25 | Testing Foundation and Core Smoke Tests | ✅ Complete |
| Step 26 | Error-Path Hardening and CLI Safety Pass | ✅ Complete |

### What Step 26 adds

- `CliUsageError`, `MissingArtifactError`, `SafeModeError` error classes
- `get_error_title()` and `get_recovery_hint()` helper functions
- `src/cli_safety.py` — mode validation, conflict detection, flag dependency checks
- Interactive mode terminal guard
- `print_clean_exception()` — clean errors by default, traceback only with `--debug`
- Hardened main routing with `validate_cli_args()` before every command

```bash
# These now fail cleanly with helpful messages:
python main.py --mode bad-mode
python main.py --dashboard --health-check
python main.py --train-iters 2

# Debug mode shows full traceback:
python main.py --debug --mode bad-mode
```

> By default, ForgeMind Studio hides raw tracebacks and shows clean recovery hints. Use `--debug` only when you need developer-level traceback details.


---

## Phase 7 Release Prep Status

| Step | Name | Status |
|------|------|--------|
| Step 25 | Testing Foundation and Core Smoke Tests | ✅ Complete |
| Step 26 | Error-Path Hardening and CLI Safety Pass | ✅ Complete |
| Step 27 | Release Documentation and Packaging Prep | ✅ Complete |

### Release preparation commands

```bash
python main.py --release-prep
python -m src.release_prep
```

### Release documentation

| File | Purpose |
|---|---|
| `docs/COMMAND_MAP.md` | Complete CLI command reference |
| `docs/PACKAGING_GUIDE.md` | Pre-packaging guidance |
| `docs/RELEASE_CHECKLIST.md` | Release readiness checklist |
| `docs/OFFLINE_USAGE.md` | Offline usage guide |
| `docs/SAFETY_AND_PRIVACY.md` | Privacy and safety notes |
| `docs/CHANGELOG.md` | Project change history |

> **Note:** Step 27 does not build a package, release archive, installer, executable, or publishable distribution. It prepares documentation and release readiness checks only.

---

## Future Platform Direction: Sovereign AI Studio

> **Note:** ForgeMind Studio is fully preserved and operational. This section describes
> the planned future direction. The Sovereign AI Studio application has not been implemented yet.

**ForgeMind Studio remains preserved.** All existing CLI commands, configuration schemas,
tokenizer formats, shard formats, checkpoint formats, and model behavior remain authoritative
for current runtime use. Nothing in this section changes existing ForgeMind functionality.

**NanoText-Core remains the scratch-model research engine.** The full dataset preparation,
custom BPE tokenizer, binary shards, Transformer architecture, training, validation,
checkpointing, local inference, and diagnostics pipeline is intact and unchanged.

**Sovereign AI Studio** is the planned future local-first desktop AI platform that will
eventually be built around this ForgeMind foundation. Key confirmed decisions:

- The future primary product is a cross-platform desktop application (Windows, macOS, Linux)
- The platform is local-first — external services are optional and user-controlled
- ForgeMind Studio will become the **Sovereign Model Lab** foundation inside Sovereign AI Studio
- Six initial specialist agents are planned: Sovereign Assistant, Sovereign Coder, Sovereign Writer, Sovereign Business, Sovereign Research, Sovereign Market
- A central orchestrator called **Sovereign Core** will manage routing, permissions, and approvals
- No private datacenter is required for the initial project
- External LLM providers are optional teachers and fallbacks — never mandatory
- The approved roadmap contains **18 phases and 110 steps**
- Current progress: **Phase 4, Step 19** — Phase 3 complete. Secure Python backend foundation implemented.
- **Phase 4 has started.** The secure Python backend foundation now exists. The service uses FastAPI, Uvicorn, and Pydantic. It binds only to 127.0.0.1 with an OS-assigned ephemeral port. Protected endpoints require bearer authentication. A machine-readable startup descriptor is available. API documentation is disabled by default.
- **The desktop does not yet start or connect to the backend.** That integration belongs to Phase 4 Step 20.
- Database, models, providers, agents, tools, and memory remain unimplemented.
- **Phase 4 Step 20** will add Electron-owned backend lifecycle and authenticated desktop communication.

See [`docs/sovereign/engineering/backend/README.md`](docs/sovereign/engineering/backend/README.md) for backend documentation.  
See [`docs/sovereign/engineering/desktop/ACCESSIBILITY_RESPONSIVE_VISUAL_MANIFEST.json`](docs/sovereign/engineering/desktop/ACCESSIBILITY_RESPONSIVE_VISUAL_MANIFEST.json) for the Phase 3 quality status.
- Internal alpha target: **Phase 10, Step 63**
- Practical MVP target: **Phase 11, Step 70**
- Production beta target: **Phase 17, Step 105**
- Version 1.0 target: **Phase 18, Step 110**
- Six MVP specialists defined: Sovereign Assistant, Sovereign Coder, Sovereign Writer, Sovereign Business, Sovereign Research, Sovereign Market
- Technology stack: Electron + React + TypeScript (desktop), Python + FastAPI-compatible (backend), SQLite (storage)

**Phase 3 has started.** The first secure desktop application shell now exists. Electron main, preload, and React renderer boundaries are implemented. A typed IPC contract returns runtime information. The native title bar is enabled. Dark foundation UI is active. 70 desktop tests pass. The Python backend is not connected. Step 14 will add the main navigation and workspace layout.

For AI coding agent instructions, see [`AGENTS.md`](AGENTS.md).
For desktop documentation, see [`apps/desktop/README.md`](apps/desktop/README.md) and [`docs/sovereign/engineering/desktop/README.md`](docs/sovereign/engineering/desktop/README.md).

**The Sovereign application is not yet implemented.** No Sovereign desktop UI, agent
framework, model runtime, provider integration, or orchestration layer exists in this
repository.

**The Sovereign application is not yet implemented.** No Sovereign desktop UI, agent
framework, model runtime, provider integration, or orchestration layer exists in this
repository.

### Documentation Links

| Document | Purpose |
|---|---|
| [`docs/sovereign/README.md`](docs/sovereign/README.md) | Sovereign AI Studio documentation index |
| [`docs/sovereign/SOVEREIGN_AI_STUDIO_VISION.md`](docs/sovereign/SOVEREIGN_AI_STUDIO_VISION.md) | Full platform vision and strategy |
| [`docs/sovereign/PRODUCT_PRINCIPLES.md`](docs/sovereign/PRODUCT_PRINCIPLES.md) | Binding product principles |
| [`docs/sovereign/IDENTITY_AND_TERMINOLOGY.md`](docs/sovereign/IDENTITY_AND_TERMINOLOGY.md) | Official naming and term definitions |
| [`docs/sovereign/STRATEGIC_CAPABILITY_MAP.md`](docs/sovereign/STRATEGIC_CAPABILITY_MAP.md) | Capability layers and profession map |
| [`docs/sovereign/DECISION_LEDGER.md`](docs/sovereign/DECISION_LEDGER.md) | Confirmed decisions and open questions |
| [`docs/sovereign/PRODUCT_SCOPE.md`](docs/sovereign/PRODUCT_SCOPE.md) | Product scope, workflows, and boundaries |
| [`docs/sovereign/SUCCESS_CRITERIA_AND_KPIS.md`](docs/sovereign/SUCCESS_CRITERIA_AND_KPIS.md) | Success criteria and release gates |
| [`docs/sovereign/NON_GOALS_AND_EXCLUSIONS.md`](docs/sovereign/NON_GOALS_AND_EXCLUSIONS.md) | Non-goals and exclusions |
| [`docs/legacy/FORGEMIND_BASELINE_FREEZE.md`](docs/legacy/FORGEMIND_BASELINE_FREEZE.md) | Legacy baseline freeze record |
| [`docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md`](docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md) | Legacy compatibility contract |

For current ForgeMind Studio commands and usage, the existing documentation above this
section remains authoritative.
