# ForgeMind Studio — Training Guide

> **Status:** Phase 4, Step 16 — Full training engine active. Phase 4 complete.
> Inference sampling begins in Phase 5.

---

## Training Prerequisites

Before future model training can run, these files must exist on disk:

| File | Created by |
|---|---|
| `data/shards/train.bin` | `python main.py --mode prepare-data` |
| `data/shards/val.bin` | `python main.py --mode prepare-data` |
| `data/shards/meta.json` | `python main.py --mode prepare-data` |
| `data/processed/tokenizer.json` | `python main.py --mode prepare-data` |

To create all of them and verify batch loading in one command:

```bash
python main.py --mode prepare-data
```

---

## Data Loader Readiness

The batch loader is now active. Verify it works independently:

```bash
python -m src.dataset
```

The function ``src.dataset.get_batch()`` is the future training engine's batch provider. Future training code will call:

```python
x, y = get_batch("train", batch_size=8, block_size=256, device="auto")
```

Expected tensor shapes:

| Tensor | Shape | Dtype | Description |
|---|---|---|---|
| `x` | `[batch_size, block_size]` | `torch.long` | Input token IDs |
| `y` | `[batch_size, block_size]` | `torch.long` | Next-token targets (x shifted one token ahead) |

`x` contains input token IDs. `y` contains the next-token targets — each position in `y` holds the token that follows the corresponding position in `x`. This is the standard next-token prediction objective used to train language models.

Both tensors use ``torch.long`` because PyTorch embedding layers require integer token IDs in this dtype.

> **Warning:** Training itself is still not implemented in Phase 2. Phase 3 builds the Transformer model architecture. Phase 4 builds the training loop that calls ``get_batch()`` in a loop.

---

## Attention Layer Readiness

The causal self-attention module is now active. Verify it before building Transformer blocks:

```bash
python main.py --check-attention
```

Or run both model config check and attention smoke test:

```bash
python -m src.model
```

Expected input/output shapes:

| Tensor | Shape |
|---|---|
| Input `x` | `[batch_size, sequence_length, n_embd]` |
| Output `y` | `[batch_size, sequence_length, n_embd]` |

Attention uses causal masking: each token can only attend to itself and previous tokens, never to future tokens. This is what makes the Transformer a decoder (generative) model rather than an encoder.

> **Warning:** Do not start training until Phase 3 model architecture and Phase 4 training engine are complete. The next model steps will add: Transformer MLP, Transformer Block, full model class, forward pass, and cross-entropy loss.

---

## Transformer Block Readiness

The Transformer block is active. See `python main.py --check-blocks` above.

---

## Full Model Readiness

The complete `LocalForgeSLM` is now active. Verify it:

```bash
python main.py --check-full-model
```

Or run all checks at once:

```bash
python -m src.model
```

Expected shapes:

| Tensor | Shape |
|---|---|
| Input token IDs | `[batch_size, sequence_length]` |
| Targets | `[batch_size, sequence_length]` |
| Logits | `[batch_size, sequence_length, vocab_size]` |
| Loss | scalar tensor |

Training is not active yet. Phase 4 will connect this model to the memmap dataset loader, optimizer, validation loop, logging, and checkpoint saving.

---

## Current State

The training engine and Transformer model architecture have not been implemented yet. These will be added in Phase 3 (model) and Phase 4 (training).

Running `python main.py --mode train` currently shows a Coming Soon panel.

---

## Phase 4, Step 13 — Training Setup

The training setup module (`src/train.py`) is now active. It initialises and validates every object required before a real training loop can run.

### What the setup check does

1. Loads and validates `config/train_config.json`
2. Loads `config/model_config.json` and builds `LocalForgeConfig`
3. Sets the global random seed for reproducibility
4. Resolves the compute device (CUDA → MPS → CPU)
5. Resolves Automatic Mixed Precision (AMP) settings
6. Verifies dataset shards exist and are consistent with the model config
7. Builds `LocalForgeSLM` and moves it to the target device
8. Optionally compiles the model with `torch.compile`
9. Creates an `AdamW` optimizer (does **not** step it)
10. Calculates the effective batch size
11. Loads a small batch and runs one forward pass to confirm end-to-end readiness
12. Prints a full training-setup dashboard

### What the setup check does NOT do

- Call `loss.backward()` — Phase 4 Step 14
- Call `optimizer.step()` — Phase 4 Step 14
- Run a validation loop — Phase 4 Step 15
- Save or load checkpoints — Phase 4 Step 16

### Running the check

```bash
# Dedicated flag
python main.py --check-training-setup

# Via mode
python main.py --mode train

# Direct module run
python -m src.train
```

### Expected output

The command prints four Rich tables:

| Table | Contents |
|---|---|
| Training Hyperparameters | device, batch sizes, lr, beta1/2, grad clip, max iters |
| Dataset Readiness | vocab size, dtype, token counts, shard paths |
| Model Readiness | trainable params, vocab/block size, compile status |
| Runtime Features | AMP enabled, amp dtype, compile status |

Then a forward-only pass is run:

```
Forward pass OK — logits (2, 8, 16000), loss = 9.6784 (finite)
Training setup readiness check passed.
```

A warning is always printed to confirm the real training loop is not yet active.

### Effective batch size

The `effective_batch_size` is:

```
effective_batch_size = batch_size × gradient_accumulation_steps
```

With the defaults in `train_config.json` (`batch_size=8`, `gradient_accumulation_steps=4`), the effective batch size is **32 sequences per optimizer step**.

### AMP configuration

Mixed precision is controlled by two fields in `train_config.json`:

| Field | Default | Description |
|---|---|---|
| `use_amp` | `true` | Enable Automatic Mixed Precision |
| `amp_dtype` | `"auto"` | `"auto"`, `"float16"`, or `"bfloat16"` |

`"auto"` selects `bfloat16` on Ampere+ GPUs and falls back to `float16` on older GPUs. AMP is silently disabled on CPU.

### Model compilation

Set `"compile_model": true` in `train_config.json` to enable `torch.compile`. This requires PyTorch ≥ 2.0. Compilation failures are caught gracefully — the uncompiled model is used instead.

### Disabling AMP

If you encounter dtype or precision errors, disable AMP:

```json
"use_amp": false
```

---

## Phase 4, Step 14 — Run the Training Loop

### Prerequisites

Before running the training loop, confirm these commands all pass:

```bash
python main.py --mode prepare-data
python main.py --check-full-model
python main.py --check-training-setup
```

### Safe smoke run (2 iterations)

Always test with a short run before committing to full training:

```bash
python main.py --mode train --train-iters 2
```

This runs exactly 2 optimizer steps, writes 2 log entries to `logs/train_log.jsonl`, and exits cleanly. Use this to confirm everything works on your machine before a full run.

### Full training run

```bash
python main.py --mode train
```

Uses `max_iters` from `config/train_config.json` (default: 5000).

### Direct module commands

```bash
# Setup check only (no training)
python -m src.train --setup-only

# Smoke run — N iterations
python -m src.train --max-iters 2

# Full training loop
python -m src.train
```

### What happens during training

1. All Step 13 setup runs first (config, device, model, optimizer, AMP)
2. The setup dashboard is printed
3. The training loop begins:
   - Learning rate is computed for each iteration (cosine schedule with warmup)
   - Gradients are zeroed
   - For each micro-step in `gradient_accumulation_steps`:
     - A fresh batch is loaded from the training shard
     - Forward pass is run (under AMP context if applicable)
     - Loss is validated (NaN/Inf stops training immediately)
     - Loss is divided by accumulation steps and backward is called
   - Gradients are clipped to `grad_clip`
   - Optimizer step is taken
4. Every `log_interval` steps, a progress line is printed and a JSONL record is written

### Learning rate schedule

The scheduler uses linear warmup followed by cosine decay:

| Phase | Iterations | Behaviour |
|---|---|---|
| Warmup | 0 → `warmup_iters` | LR increases linearly from 0 to `learning_rate` |
| Cosine decay | `warmup_iters` → `lr_decay_iters` | LR decays from `learning_rate` to `min_learning_rate` |
| Floor | > `lr_decay_iters` | LR stays at `min_learning_rate` |

Config fields:

| Field | Default | Description |
|---|---|---|
| `learning_rate` | 0.0003 | Peak learning rate |
| `min_learning_rate` | 0.00003 | Minimum learning rate |
| `warmup_iters` | 200 | Linear warmup steps |
| `lr_decay_iters` | 5000 | End of cosine decay |

### Effective batch size

```
effective_batch_size = batch_size × gradient_accumulation_steps
```

Default: `8 × 4 = 32` sequences per optimizer step.

Increase `gradient_accumulation_steps` and reduce `batch_size` if you run out of memory — the effective batch size stays the same.

### JSONL training log

Training metrics are written to `logs/train_log.jsonl`. Each line is a JSON object:

```json
{"type": "train", "created_at": "...", "iteration": 10, "train_loss": 9.48, "learning_rate": 0.00015, "tokens_seen": 20480, "elapsed_seconds": 12.3, "device": "cpu", "batch_size": 8, "block_size": 256, "gradient_accumulation_steps": 4}
```

The log contains metrics only — no model weights, no tensors.

### Memory tuning

If you run out of memory (CUDA OOM):

1. Reduce `batch_size` (e.g. 4 or 2)
2. Increase `gradient_accumulation_steps` to compensate
3. Reduce `block_size` in `config/model_config.json`
4. Reduce `n_embd`, `n_layer`, or `n_head` in `config/model_config.json`

### What is NOT available yet

- Validation loss — Step 15
- Checkpoint saving (`best.pt`, `latest.pt`) — Step 16
- Resume from checkpoint — Step 16

Do not expect checkpoint files to appear after training in Step 14.

---

## Phase 4, Step 15 — Train with Validation

### Prerequisites

Before running training with validation, confirm all these pass:

```bash
python main.py --mode prepare-data
python main.py --check-full-model
python main.py --check-training-setup
python main.py --check-validation
```

### Validation-only check (no training)

Verify validation works without running any training updates:

```bash
python main.py --check-validation
# or
python -m src.train --validate-only
```

This loads the model and dataset, runs `eval_iters` batches on both the training and validation splits, reports both losses, and exits. No `backward()`, no optimizer step, no checkpoint saved.

### Safe smoke run with validation

```bash
python main.py --mode train --train-iters 2
```

Runs 2 training iterations, then runs final validation at the end.

### Full training run with validation

```bash
python main.py --mode train
```

Uses `max_iters` from `config/train_config.json`. Validation runs every `eval_interval` steps and at the final iteration.

### Direct module commands

```bash
python -m src.train --setup-only      # setup check, no training
python -m src.train --validate-only   # validation check, no training
python -m src.train --max-iters 2     # 2 iterations + final validation
python -m src.train                   # full training run
```

### How validation works

1. Every `eval_interval` training steps, validation is triggered automatically
2. Validation also runs at the very last training iteration (even if not on interval)
3. During validation:
   - Model is set to `eval()` mode
   - `torch.no_grad()` is used — no gradients computed
   - `eval_iters` batches are loaded from the **training split** (for train estimate)
   - `eval_iters` batches are loaded from the **validation split** (for val loss)
   - Both losses are averaged
   - Model is restored to `train()` mode
4. Results are printed to the console and appended to `logs/train_log.jsonl`

### Overfitting warning

After each validation, the engine checks:

- If `val_loss - train_loss > 0.5` **and** `val_loss / train_loss > 1.25`
- If both conditions are true, a warning is printed

The warning does **not** stop training — it is informational only.

To disable it:
```json
"overfitting_warning_enabled": false
```

### Validation config fields

| Field | Default | Description |
|---|---|---|
| `eval_interval` | 250 | Run validation every N optimizer steps |
| `eval_iters` | 50 | Batches to average per evaluation |
| `overfitting_warning_enabled` | true | Enable/disable overfitting warning |

### JSONL log format

Both train and validation records are written to `logs/train_log.jsonl`.

Train record:
```json
{"type": "train", "created_at": "...", "iteration": 10, "train_loss": 9.48, "learning_rate": 0.00015, "tokens_seen": 20480, "elapsed_seconds": 12.3, "device": "cpu", "batch_size": 8, "block_size": 256, "gradient_accumulation_steps": 4}
```

Validation record:
```json
{"type": "validation", "created_at": "...", "iteration": 2, "train_loss_estimate": 9.31, "val_loss": 9.47, "elapsed_seconds": 45.2, "device": "cpu", "eval_iters": 50, "overfitting_warning": false, "overfitting_message": "No strong overfitting warning detected."}
```

### Important notes

- Validation uses `model.eval()` and `torch.no_grad()`. It does not call `backward()`, `optimizer.step()`, or any checkpoint saving.
- Validation does not update model weights.
- No validation appears in the console output unless the final iteration or an `eval_interval` step is reached.
- For a 2-iteration smoke run, validation runs at the end of iteration 2.

### What is NOT available yet

- Checkpoint saving (`best.pt`, `latest.pt`) — Step 16
- Resume from checkpoint — Step 16
- Best model selection — Step 16

Do not expect checkpoint files to appear after training in Step 15.

---

## What Training Will Require (Future)

Once implemented, training will need:

1. A clean `.txt` dataset placed in `data/input/`
2. A trained BPE tokenizer — `data/processed/tokenizer.json`
3. Binary token shards — `data/shards/train.bin` and `data/shards/val.bin`
4. A training config JSON — `config/train_config.json`
5. PyTorch installed with appropriate device support

---

## Future Training Command

When the training engine is ready, the command will be:

```bash
python main.py --mode train
```

Configuration options (hyperparameters, paths, device) will be set via `config/train_config.json`.

---

## Future Training Features

- Configurable model size (layers, heads, embedding dimensions)
- Gradient accumulation for small-memory machines
- Checkpoint saving at configurable intervals
- Validation loss tracking
- Resume from checkpoint support

---

## Next Steps for Now

1. Run `python main.py --mode prepare-data` to generate all data pipeline outputs
2. Verify `data/shards/train.bin` and `data/shards/val.bin` exist
3. Wait for Phase 3 (model architecture) and Phase 4 (training engine)


---

## Phase 4, Step 16 — Train with Checkpoints and Resume

### Prerequisites

```bash
python main.py --mode prepare-data
python main.py --check-full-model
python main.py --check-training-setup
python main.py --check-validation
python main.py --check-checkpoints
```

### Validate checkpoint configuration

```bash
python main.py --check-checkpoints
# or
python -m src.checkpoint
```

Confirms all checkpoint paths are valid relative paths. Does not save or load weights.

### Safe smoke run (creates checkpoints)

```bash
python main.py --mode train --train-iters 2
```

Runs 2 training iterations, runs final validation, saves `checkpoints/latest.pt` and `checkpoints/best.pt`.

### Full training run

```bash
python main.py --mode train
```

### Resume training

```bash
python main.py --resume-training --train-iters 100
```

`--train-iters` is the **target maximum iteration**, not an additional count. If the checkpoint was saved at iteration 50, this runs from iteration 51 to 100.

### Direct module commands

```bash
python -m src.checkpoint                        # checkpoint readiness check
python -m src.train --resume-check              # load checkpoint, no training
python -m src.train --max-iters 2               # 2 iterations + checkpoint
python -m src.train --max-iters 4 --resume      # resume to iteration 4
python -m src.train                             # full training run
```

### Checkpoint files

| File | Contents |
|---|---|
| `checkpoints/latest.pt` | Full resume: model + optimizer + scaler + all metadata |
| `checkpoints/best.pt` | Full resume: saved when validation loss improves |
| `checkpoints/latest.safetensors` | Model weights only (optional export) |
| `checkpoints/best.safetensors` | Model weights only (optional export) |

Only `.pt` files can resume full training. Safetensors exports do not contain optimizer state.

### Keyboard interrupt

If you press Ctrl+C during training, ForgeMind Studio attempts to save `checkpoints/latest.pt` before exiting.

### Safetensors export

Set in `config/train_config.json`:
```json
"save_safetensors_if_available": true
```

Requires `pip install safetensors`. If the library is not installed, the `.pt` checkpoint still saves normally.


---

## Checking Training Readiness with the Dashboard

Run the dashboard at any time to get a read-only overview of training artifacts:

```bash
python main.py --dashboard
```

The dashboard shows whether dataset shards, checkpoints, and logs exist. It does not run training. For full training setup validation, still use:

```bash
python main.py --check-training-setup
```


---

## Deep Health Checks Before Training

Run deep health checks to verify tokenizer, shards, config consistency, checkpoints, and logs:

```bash
python main.py --health-check
```

For real training setup validation, still use:
```bash
python main.py --check-training-setup
```


---

## Repair Suggestions Before Training

If training setup fails, get safe repair guidance:

```bash
python main.py --repair-plan
```

It may recommend fixing config JSON, regenerating data, or running a training smoke run. It will not run training automatically.


---

## Export Training Readiness Report

Export a Markdown report showing config, data, shard, checkpoint, and training log status:

```bash
python main.py --export-diagnostics --export-format markdown
```

It does not train, validate, or modify checkpoints.


---

## Testing Before Training

```bash
python main.py --run-tests --smoke-tests
python main.py --check-training-setup
```

Smoke tests verify imports, tiny model forward pass, and CLI behavior without training.


---

## Training Command Safety

`--train-iters` is only valid with `--mode train` or `--resume-training`:

```bash
python main.py --mode train --train-iters 2
python main.py --resume-training --train-iters 100
```

Conflicting commands are blocked. Missing data artifacts show recovery hints.


---

## Training Artifacts and Release Prep

Training creates local checkpoints and logs that may contain private paths or training data patterns. Before any distribution, review:

```bash
python main.py --release-prep
```

This warns about `checkpoints/`, `logs/`, and `data/` folders.
