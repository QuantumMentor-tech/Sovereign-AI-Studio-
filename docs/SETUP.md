# ForgeMind Studio — Setup Guide

> **Status:** Phase 2, Step 8 — Memmap batch loading active.
> Full feature setup instructions will be expanded in later phases.

---

## Requirements

- Python 3.10 or higher
- pip (comes with Python)
- A terminal (Command Prompt, PowerShell, bash, zsh, etc.)
- Optional: A CUDA-capable GPU for faster training (CPU is fully supported)

---

## Step 1: Create a Virtual Environment

Navigate into the project folder and create a virtual environment:

```bash
python -m venv .venv
```

Using a virtual environment keeps project dependencies isolated from your system Python.

---

## Step 2: Activate the Virtual Environment

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

You should see `(.venv)` appear in your terminal prompt when it is active.

---

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

> **PyTorch Note:** If you want GPU (CUDA) support, install PyTorch separately
> before running the above command. Visit:
> https://pytorch.org/get-started/locally/
> for the correct install command for your OS and CUDA version.

---

## Step 4: Run the Starter App

```bash
python main.py
```

You should see the ForgeMind Studio startup banner confirming the workspace is ready.

---

## Folder Notes

| Folder              | Purpose                                      |
|---------------------|----------------------------------------------|
| `config/`           | JSON config files (added in Phase 1, Step 2) |
| `data/input/`       | Place raw `.txt` training files here         |
| `data/processed/`   | Auto-generated processed token data          |
| `data/shards/`      | Auto-generated binary shard files            |
| `checkpoints/`      | Saved model checkpoints                      |
| `logs/`             | Training and runtime logs                    |

Do not delete `.gitkeep` files — they preserve empty tracked folders in Git.

---

## Configuration Check

Config files live in the `config/` folder. You can open and edit them directly in VS Code.

Rules to follow when editing config files:

- **Do not use absolute paths.** All `_dir` and `_path` values must be relative to the project root (e.g., `"data/input"`, not `"C:/Users/you/project/data/input"`). This keeps the project portable across machines.
- **Keep `vocab_size` consistent.** The `vocab_size` field must be the same value in both `config/data_config.json` and `config/model_config.json`. If they differ, the model embedding table will be the wrong size for the tokenizer vocabulary.
- **Keep `n_embd` divisible by `n_head`.** In `config/model_config.json`, the `n_embd` value must divide evenly by `n_head`. For example, `n_embd: 512` and `n_head: 8` works because `512 / 8 = 64`. If this rule is violated, multi-head attention will fail at runtime.
- **Do not add comments to JSON files.** JSON does not support `//` or `/* */` comments. Adding them will break JSON parsing.
- **Do not add trailing commas.** A trailing comma after the last key-value pair in a JSON object is invalid. Always check your edits before saving.
- **Do not add API keys or cloud endpoints.** ForgeMind Studio is fully offline. No cloud fields should ever appear in the config files.

---

## Utility Layer Check

After completing setup, run:

```bash
python main.py
```

Expected output sections:
- **Project banner** — the ForgeMind Studio header panel
- **Status Check table** — all four config files should show `[OK]`
- **Config consistency** — a panel confirming checks passed (or warnings if values look wrong)
- **Compute Device table** — shows whether CUDA, MPS, or CPU was detected
- **Seed Setup table** — shows which libraries were seeded successfully
- **Ready message** — confirms Phase 1, Step 3 is active

If any config files show `[MISSING]`, re-run Phase 1 Step 2 setup or check the `config/` folder directly.

---

## Running the Basic CLI Shell

After completing setup, the full CLI is available. Start with the default boot:

```bash
python main.py
```

Expected output sections:
- Project banner
- Config file status table (all four should show `[OK]`)
- Config consistency confirmation
- Compute Device table
- Seed Setup table
- Feature readiness summary
- Useful commands list

Additional commands:

```bash
# Show version information
python main.py --status

# Verify config files
python main.py --check-config

# Show compute device
python main.py --device

# Set random seed
python main.py --seed 1337

# Show a Coming Soon panel for a future mode
python main.py --mode prepare-data
python main.py --mode train
python main.py --mode sample
python main.py --mode diagnostics
```

The mode commands will show "Coming Soon" panels in Phase 1 — this is expected behavior, not an error.

---

## Add Raw Text Files

Place your `.txt` training files inside:

```
data/input/
```

Guidelines for your input files:
- Plain text format only (`.txt`)
- UTF-8 encoding recommended
- Avoid PDFs, DOCX, HTML, and copied web content for now — the pipeline expects clean plain text
- Only use files you own, created yourself, or have permission to use for training

Once your files are in place, run the text cleaning pipeline:

```bash
python main.py --mode prepare-data
```

Expected outputs after the pipeline completes:

| File | Description |
|---|---|
| `data/processed/corpus_clean.txt` | Merged cleaned text, ready for tokenizer training |
| `data/processed/cleaning_report.json` | Per-file processing report (used, skipped, errors) |

You can also run the pipeline module directly:

```bash
python -m src.data_prep
```

> **Note:** Memmap batch loading is not active yet (coming in Step 8). Model training is not active yet (Phase 3+).

---

## Validate Memmap Batch Loading

After generating binary shards, you can validate the batch loader directly:

```bash
python -m src.dataset
```

Expected behavior:
- Loads metadata from `data/shards/meta.json`
- Opens `train.bin` and `val.bin` with NumPy memmap (read-only, not loaded into RAM)
- Creates one train batch of shape `[batch_size, block_size]`
- Creates one validation batch of shape `[batch_size, block_size]`
- Confirms both tensors use `torch.long`
- Moves tensors to the detected device (CPU, CUDA, or MPS)
- Prints a summary table

You can also run the entire Phase 2 pipeline in one command:

```bash
python main.py --mode prepare-data
```

This runs all four Phase 2 stages — text cleaning, tokenizer training, shard generation, and batch loader smoke test — in sequence.

Expected Phase 2 outputs after the full pipeline:

| File | Description |
|---|---|
| `data/processed/corpus_clean.txt` | Cleaned merged corpus |
| `data/processed/cleaning_report.json` | Per-file cleaning audit |
| `data/processed/tokenizer.json` | Trained BPE tokenizer |
| `data/processed/tokenizer_report.json` | Tokenizer training summary |
| `data/shards/train.bin` | Training token IDs (binary) |
| `data/shards/val.bin` | Validation token IDs (binary) |
| `data/shards/meta.json` | Shard metadata for training code |
| `data/shards/shard_report.json` | Shard generation summary |

> **Note:** Model training is not active yet. Training begins after model architecture is implemented in Phase 3.


---

## Unified Dashboard

After setting up the project, you can view the status of all files and modules at any time using the dashboard:

```bash
python main.py --dashboard
python main.py --mode diagnostics
python -m src.diagnostics
```

The dashboard is **read-only** — it does not modify any files, run training, or generate text. It shows:

- Which config files exist and are valid JSON
- Whether tokenizer and shard files have been created
- Whether checkpoint files exist
- Whether the training log has been written
- Recommended next actions based on current status

Use it anytime to quickly check project readiness.


---

## Deep Health Checks

After setup, run deep health checks to verify project consistency:

```bash
python main.py --health-check
python -m src.diagnostics --health
```

Use after:
- Setting up the project for the first time
- Changing any config file
- After training to verify checkpoints and logs

It is read-only — it does not modify any files.


---

## Safe Repair Suggestions

If the dashboard or health check shows issues, get prioritised repair guidance:

```bash
python main.py --repair-plan
python -m src.diagnostics --repair-plan
```

Recommended setup workflow:
```bash
python main.py --dashboard
python main.py --health-check
python main.py --repair-plan
```

The repair plan is read-only — it does not modify files or execute commands.


---

## Exporting Diagnostics Reports

Export all diagnostics data to local files for debugging or review:

```bash
python main.py --export-diagnostics
python main.py --export-diagnostics --export-format markdown
python -m src.diagnostics --export
```

Reports are created under `reports/diagnostics/`. Normal dashboard and health check commands do not create files. Export is optional.


---

## Running Tests After Setup

```bash
python main.py --run-tests --smoke-tests
python -m pytest
```

Smoke tests are fast and require no data artifacts. Full tests still only use CPU and do not modify any files.


---

## CLI Safety Checks

ForgeMind Studio now validates CLI arguments before running commands:

- Only one primary action at a time is allowed
- `--train-iters` requires `--mode train` or `--resume-training`
- `--smoke-tests` requires `--run-tests`
- Interactive mode requires a real terminal

```bash
python main.py --dashboard        # correct
python main.py --health-check     # correct
python main.py --debug --health-check  # debug mode shows traceback
```

Use `--help` to inspect all available commands.


---

## Release Preparation Check

```bash
python main.py --release-prep
```

Shows release documentation status, test file status, config metadata status, and runtime artifact warnings. Does not build anything.
