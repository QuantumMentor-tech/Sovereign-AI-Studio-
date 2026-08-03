# ForgeMind Studio Offline Usage Guide

> ForgeMind Studio is designed to work entirely offline after initial setup.

---

## Offline Promise

ForgeMind Studio does **not** require:
- Any cloud API
- Any pretrained model download during normal operation
- Internet access during training or inference
- Remote data sources

Everything runs on your local machine.

---

## What Works Offline

- Text cleaning and corpus preparation
- BPE tokenizer training
- Binary token shard generation
- Model training and validation
- Checkpoint saving and loading
- Resume training
- Local text generation
- Diagnostics dashboard
- Deep health checks
- Safe repair suggestions
- Diagnostics export
- Test suite

---

## What Requires Local Files

| Step | Required Local File |
|---|---|
| Data preparation | `.txt` files in `data/input/` |
| Tokenizer training | Text corpus in `data/processed/corpus_clean.txt` |
| Training | Shards in `data/shards/` |
| Inference | `data/processed/tokenizer.json` + `checkpoints/latest.pt` |
| Resume training | `checkpoints/latest.pt` or `checkpoints/best.pt` |

---

## First-Time Setup (Requires Internet Once)

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
source .venv/bin/activate

# Install dependencies (requires internet once)
pip install -r requirements.txt
```

After this, all operations are fully offline.

---

## Running Data Preparation Offline

```bash
python main.py --mode prepare-data
```

Requires: `.txt` files in `data/input/`

---

## Training Offline

```bash
# Quick test (2 iterations)
python main.py --mode train --train-iters 2

# Full training run
python main.py --mode train
```

No internet required.

---

## Inference Offline

```bash
python main.py --generate
python main.py --interactive
```

Requires: tokenizer + checkpoint created by local training.

---

## Diagnostics Offline

```bash
python main.py --dashboard
python main.py --health-check
python main.py --repair-plan
python main.py --export-diagnostics
```

All diagnostics are local-only. No data is sent anywhere.

---

## Testing Offline

```bash
python main.py --run-tests --smoke-tests
python -m pytest
```

Tests run entirely locally. No internet required.

---

## Common Offline Problems

**Missing tokenizer or shards:**
```bash
python main.py --mode prepare-data
```

**Missing checkpoint:**
```bash
python main.py --mode train --train-iters 2
```

**Dependencies not installed:**
```bash
pip install -r requirements.txt
```

---

## Safety Notes

- Raw training data stays in `data/input/` — it is not uploaded anywhere.
- Checkpoints stay in `checkpoints/` — they are not uploaded anywhere.
- Logs stay in `logs/` — they are not uploaded anywhere.
- Diagnostics reports stay in `reports/diagnostics/` — they are not uploaded anywhere.
