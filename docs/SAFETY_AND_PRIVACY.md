# ForgeMind Studio Safety and Privacy Notes

---

## Local-Only Design

ForgeMind Studio is designed for fully local, offline operation.

- No telemetry is collected.
- No usage data is sent to any server.
- No pretrained model is downloaded automatically.
- No cloud API is called.
- All computations run on your local machine.

---

## Data Privacy

**Raw training data (`data/input/`)**

- Your raw `.txt` files stay entirely on your machine.
- They are never uploaded, shared, or processed remotely.
- If your raw data contains private text (emails, documents, code), only you have access to it.

**Processed data (`data/processed/`, `data/shards/`)**

- The tokenizer and binary shards are derived from your raw data.
- They encode vocabulary and token patterns from your training corpus.
- Do not distribute tokenizer or shard files if they were trained on private content.

---

## Checkpoint Privacy

**Model checkpoints (`checkpoints/`)**

- Trained model weights may encode patterns from your training data.
- Language models can potentially reproduce fragments of training text.
- Do not distribute checkpoints trained on private or sensitive data without careful review.
- Safetensors exports (model-only) have the same concern.

---

## Logs and Reports

**Training logs (`logs/train_log.jsonl`)**

- Logs contain metrics, loss values, and iteration counts.
- Logs may contain local file paths from your machine.
- Review logs before sharing.

**Diagnostics reports (`reports/diagnostics/`)**

- Exported reports contain project status, health check results, and config summaries.
- They do not include model weights, raw training text, or binary shard contents.
- Review reports before sharing — they may reference local paths.

---

## What Not to Share Publicly

Without explicit review:

- `data/input/` — raw text data
- `data/processed/` — tokenizer and processed corpus
- `data/shards/` — binary token shards
- `checkpoints/` — trained model weights
- `logs/` — training logs
- `reports/diagnostics/` — exported diagnostics

---

## Safe Distribution Rules

A safe public release typically includes only:

- `src/` — source code
- `config/` — template config files
- `docs/` — documentation
- `tests/` — test suite
- `README.md`, `requirements.txt`, `pyproject.toml`, `LICENSE`, `main.py`

Runtime artifacts (data, checkpoints, logs, reports) should be excluded unless intentionally released as part of a demo.

---

## User Responsibility

The user is responsible for:
- The content of their raw training data
- The privacy implications of distributing trained checkpoints
- Reviewing diagnostics exports before sharing

ForgeMind Studio is an educational toolkit. It does not make privacy decisions for the user.

---

## No Cloud Telemetry

ForgeMind Studio contains no analytics, tracking, or telemetry code. No information about your usage, data, or hardware leaves your machine.

---

## No Pretrained Model Download

ForgeMind Studio does not download any pretrained model during normal operation. All model weights are trained locally by the user from scratch using their own data.
