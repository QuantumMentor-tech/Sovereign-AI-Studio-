# ForgeMind Studio — Troubleshooting Guide

> **Status:** Phase 5, Step 20 — Streaming and interactive mode active. Phase 5 complete.
> This guide will grow as more features are implemented.

---

## General Rules Before Asking for Help

Before reporting an issue, verify these basics:

1. Your Python version is 3.10 or higher
2. You are using a virtual environment
3. You have installed dependencies with `pip install -r requirements.txt`
4. You are running commands from inside the `ForgeMind-Studio/` folder

---

## Python Version Check

```bash
python --version
```

If you see Python 3.9 or lower, install a newer version from:
https://www.python.org/downloads/

ForgeMind Studio requires Python **3.10 or higher**.

---

## Virtual Environment Issues

**Problem:** `pip install` installs to your system Python instead of the project.

**Fix:** Make sure your virtual environment is active. You should see `(.venv)` in your terminal prompt.

Activate it:

- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

---

## Dependency Install Issues

**Problem:** `pip install -r requirements.txt` fails for `torch`.

**Fix:** PyTorch installation can differ by OS and hardware. Install it manually first:

Visit: https://pytorch.org/get-started/locally/

Select your OS, package manager, and CUDA version, then run the provided install command before running `pip install -r requirements.txt`.

---

## Missing Module Errors

**Problem:** `ModuleNotFoundError` when running `python main.py`.

**Fix:**
1. Make sure your virtual environment is active
2. Run `pip install -r requirements.txt` again
3. Confirm you are in the `ForgeMind-Studio/` root directory when running the command

---

## Do Not Delete `.gitkeep` Files

`.gitkeep` files exist in empty folders to keep those folders tracked by Git.

If you delete them, Git will stop tracking the empty folders and the project
structure will break when others clone the repository.

Leave all `.gitkeep` files in place.

---

## Where to Put Your Training Data

Place raw `.txt` text files inside:

```
data/input/
```

Do not place training files in `data/processed/` or `data/shards/` —
those folders are for auto-generated pipeline output only.

---

## GPU Not Being Used

**Problem:** Training is running on CPU even though you have a GPU.

**Fix (future step):** Device detection will be added in the training engine phase.
For now, `cpu` is the only active device. CUDA and MPS support will be added later.

---

## Still Stuck?

Check the following docs:

- `docs/SETUP.md` — environment setup
- `docs/TRAINING_GUIDE.md` — training workflow (when available)
- `docs/INFERENCE_GUIDE.md` — inference workflow (when available)
- `README.md` — project overview and quickstart

---

## Missing Config File

**Problem:** `python main.py` shows `[MISSING]` next to one or more config files.

**Fix:**
1. Check that the `config/` folder exists inside `ForgeMind-Studio/`
2. Confirm all four files are present:
   - `config/data_config.json`
   - `config/model_config.json`
   - `config/train_config.json`
   - `config/sample_config.json`
3. If any are absent, re-run the Phase 1, Step 2 setup to restore them
4. Do not rename or move config files — the loader expects them at these exact paths

---

## Invalid JSON in a Config File

**Problem:** A `ConfigError` panel appears saying a config file contains invalid JSON.

**Fix:**
- JSON does not support comments. Remove any `//` or `/* */` lines you may have added
- JSON does not allow trailing commas. Remove the comma after the last entry in any object or array
- Open the file in VS Code — it will highlight JSON syntax errors in the Problems panel
- You can also paste the file content into a local JSON validator tool (no internet required if VS Code is installed)

---

## PyTorch Not Installed

**Problem:** The Compute Device table shows `torch_available: False`.

**What this means:** PyTorch is not yet installed in your virtual environment. The project will not crash, but training will not be possible until PyTorch is installed.

**Fix:**
```bash
pip install -r requirements.txt
```

For GPU support, install the correct PyTorch build first:
https://pytorch.org/get-started/locally/

> In Phase 1, Step 3, a missing PyTorch is handled gracefully — device detection and seed setup degrade to CPU-only mode without errors.

---

## Device Shows CPU

**Problem:** The Compute Device table shows `selected_device: cpu` even though you have a GPU.

**What this means:** This is normal in several situations:
- PyTorch was installed without CUDA support (CPU-only build)
- Your GPU driver or CUDA toolkit is not installed or outdated
- You are on an Apple machine without MPS support in your PyTorch version
- You are on a machine with no GPU

**What to do:**
- CPU training is fully supported — it will be slower on large models but works fine
- For CUDA GPU support, verify your driver and install the CUDA-enabled PyTorch build from https://pytorch.org/get-started/locally/
- For Apple MPS, ensure you have PyTorch 2.x and macOS 12.3 or later

---

## CLI Boot Problems

### ModuleNotFoundError: rich

**Problem:** Running `python main.py` produces `ModuleNotFoundError: No module named 'rich'`.

**Fix:**
1. Make sure your virtual environment is active (you should see `(.venv)` in your prompt)
2. Run:
   ```bash
   pip install -r requirements.txt
   ```
3. Try again

---

### Config Files Missing After Boot

**Problem:** The Status Check table shows one or more config files as `[MISSING]`.

**Fix:**
1. Verify the `config/` folder exists inside `ForgeMind-Studio/`
2. Check that all four files are present:
   - `config/data_config.json`
   - `config/model_config.json`
   - `config/train_config.json`
   - `config/sample_config.json`
3. If any are missing, re-run Phase 1, Step 2 setup to restore them
4. Do not rename or move config files — the loader expects them at these exact paths

---

### Device Shows CPU

**Problem:** The Compute Device table shows `selected_device: cpu`.

**What this means:** CPU fallback is normal. It happens when:
- PyTorch was installed as a CPU-only build
- No compatible NVIDIA GPU or Apple Silicon GPU is detected
- You are on a machine without a GPU

**What to do:**
- CPU mode works fully for Phase 1 — no GPU is required
- Training (coming in Phase 4) will be slower on CPU with larger models
- For CUDA GPU support, install the correct PyTorch build from https://pytorch.org/get-started/locally/

---

### "Coming Soon" Message Appears for a Mode

**Problem:** Running `python main.py --mode train` (or any mode) shows a "Coming Soon" panel instead of starting training.

**What this means:** This is expected in Phase 1. The mode commands are registered in the CLI as placeholder stubs. Real functionality will be added in the corresponding phase:

| Mode | Phase |
|---|---|
| `prepare-data` | Phase 2 |
| `train` | Phase 4 |
| `sample` | Phase 5 |
| `diagnostics` | Phase 6 |

Do not treat a "Coming Soon" message as a bug.

---

### Need the Full Python Traceback

**Problem:** An error panel appears but you need more detail to debug it.

**Fix:** Re-run the same command with `--debug`:

```bash
python main.py --debug
python main.py --status --debug
python main.py --mode train --debug
```

The `--debug` flag disables the clean error panel and prints the raw Python traceback instead.

---

## Text Cleaning Problems

### No Text Files Found

**Problem:** Running `python main.py --mode prepare-data` raises an error saying no `.txt` files were found.

**Cause:** The `data/input/` folder is empty or contains no `.txt` files.

**Fix:**
1. Add at least one `.txt` file inside `data/input/`
2. The project includes `data/input/sample.txt` as a starter — you can use that to test
3. Run the command again

---

### File Skipped Because It Is Too Short

**Problem:** The cleaning report shows a file with `status: "skipped"` and `reason: "below_min_text_chars"`.

**Cause:** After cleaning, the file's character count is below the `min_text_chars` threshold set in `config/data_config.json` (default: 20 characters).

**Fix:**
- Add more text to the file, or
- Lower `min_text_chars` in `config/data_config.json` to a smaller value

---

### Weird or Replaced Characters in the Corpus

**Problem:** The cleaned corpus contains `?` or replacement characters where the source text had special symbols.

**Cause:** The source file uses an encoding other than UTF-8. The pipeline uses `errors="replace"` to avoid crashing, which substitutes unreadable bytes with a replacement character.

**Fix:**
- Re-save the source file as UTF-8 plain text using your text editor
- On Windows: open in Notepad and save as "UTF-8" encoding

---

### Corpus File Is Empty or Very Short

**Problem:** `data/processed/corpus_clean.txt` was created but contains very little or no text.

**Cause:** All input files were skipped during cleaning (empty content, too short, or read errors).

**Fix:**
1. Open `data/processed/cleaning_report.json` to see the per-file status and reasons
2. Fix the issues reported (add content, fix encoding, remove blank files)
3. Run the pipeline again — it will overwrite the previous corpus

---

### Tokenizer File Is Missing (`tokenizer.json`)

**Problem:** You expected `data/processed/tokenizer.json` to be created but it does not exist.

**Cause:** Tokenizer training is not implemented until Step 6.

**Fix:** This is expected in Step 5. Wait for Step 6 to be implemented before expecting the tokenizer file.

---

### Binary Shards Are Missing (`train.bin` / `val.bin`) — Historical Note

This section is preserved for reference. Binary shard generation is now active in Step 7.

Run the full pipeline to generate all outputs:

```bash
python main.py --mode prepare-data
```

---

## Binary Shard Generation Problems

### `tokenizer.json` Missing

**Problem:** Shard generation fails saying the tokenizer file is not found.

**Cause:** Tokenizer training has not been run yet, or was skipped.

**Fix:**
```bash
python main.py --mode prepare-data
```
This runs all three pipeline stages including tokenizer training.

---

### `corpus_clean.txt` Missing

**Problem:** Shard generation fails saying the cleaned corpus is not found.

**Cause:** Text cleaning has not been run yet.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Validation Split Too Small

**Problem:** Shard generation fails with a message about the validation split being too small.

**Cause:** The dataset does not contain enough tokens for the configured `block_size`.

**Fix options:**
- Add more `.txt` files to `data/input/` (most recommended)
- Reduce `block_size` in `config/model_config.json` (e.g. from 256 to 64)
- Carefully adjust `train_ratio` in `config/data_config.json`

---

### Training Split Too Small

**Problem:** Shard generation fails with a message about the training split being too small.

**Cause:** Dataset does not contain enough tokens overall.

**Fix:**
- Add more text data to `data/input/`
- Reduce `block_size` in `config/model_config.json`

---

### `train.bin` or `val.bin` File Size Mismatch

**Problem:** Shard generation reports a byte size mismatch after writing.

**Cause:** The write was interrupted, a dtype mismatch occurred, or there was a disk issue.

**Fix:**
1. Delete only the generated shard files:
   - `data/shards/train.bin`
   - `data/shards/val.bin`
   - `data/shards/meta.json`
   - `data/shards/shard_report.json`
2. Re-run:
   ```bash
   python main.py --mode prepare-data
   ```

---

### Actual Vocab Size Smaller Than Config Vocab Size

**Problem:** The tokenizer report shows `actual_vocab_size` smaller than the requested `vocab_size`.

**Cause:** A small or repetitive dataset cannot produce as many unique BPE merge rules as the requested vocabulary size.

**What to do:** This is acceptable for early testing. Add more diverse text data for stronger training.

---

### Memmap Loader Missing

**Problem:** You want to load training batches from the `.bin` files but no loader exists yet.

**Cause:** Memmap batch loading is not implemented until Step 8.

**Fix:** This is expected in Step 7. The `.bin` files are ready — the batch loader will be added in Phase 2, Step 8.

---

## Memmap Batch Loading Problems

### `meta.json` Missing

**Problem:** `python -m src.dataset` or `python main.py --mode prepare-data` fails saying shard metadata is not found.

**Cause:** Binary shard generation has not been run yet, or the file was accidentally deleted.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### `train.bin` or `val.bin` Missing

**Problem:** The batch loader reports that a shard file is not found.

**Cause:** Shard generation failed, was skipped, or the files were deleted.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### File Size Mismatch

**Problem:** The batch loader reports a byte size mismatch for a shard file.

**Cause:** The shard write was interrupted, the dtype in metadata does not match the actual file, or the files were manually edited.

**Fix:**
1. Delete only the generated shard files:
   - `data/shards/train.bin`
   - `data/shards/val.bin`
   - `data/shards/meta.json`
   - `data/shards/shard_report.json`
2. Re-run:
   ```bash
   python main.py --mode prepare-data
   ```

---

### Dataset Too Small for Block Size

**Problem:** The batch loader reports that the shard doesn't have enough tokens for the block size.

**Cause:** The dataset is too small — there aren't enough tokens to build `x` and shifted `y` windows.

**Fix options:**
- Add more `.txt` files to `data/input/`
- Reduce `block_size` in `config/model_config.json`

---

### CUDA Requested but CPU Selected

**Problem:** You passed `device="cuda"` but the batch loader printed a warning and used CPU.

**Cause:** CUDA is not available or PyTorch was installed without CUDA support.

**What to do:**
- CPU fallback is safe and fully functional
- Future training may be slower on CPU with large models
- Visit https://pytorch.org/get-started/locally/ to install the correct CUDA build

---

### MPS Requested but CPU Selected

**Problem:** You passed `device="mps"` but the batch loader used CPU.

**Cause:** Apple Silicon MPS is not available or PyTorch does not detect it.

**What to do:**
- CPU fallback is safe
- Check that you have PyTorch 2.x and macOS 12.3 or later

---

### PyTorch Not Installed

**Problem:** `python -m src.dataset` fails with a `DataPipelineError` saying PyTorch is not installed.

**Cause:** Dependencies were not installed or the virtual environment is not active.

**Fix:**
```bash
pip install -r requirements.txt
```

---

### Token ID Out of Range

**Problem:** The batch loader raises a `DataPipelineError` saying a token ID is >= `vocab_size`.

**Cause:** The shard files and tokenizer are out of sync — shards were generated with a different tokenizer or vocabulary size.

**Fix:** Rerun the full data preparation pipeline to regenerate consistent shards:
```bash
python main.py --mode prepare-data
```

---

## Causal Self-Attention Problems

### PyTorch Not Installed

**Problem:** `python main.py --check-attention` fails saying PyTorch is not installed.

**Cause:** Dependencies were not fully installed or the virtual environment is not active.

**Fix:**
```bash
pip install -r requirements.txt
```

---

### `n_embd` is Not Divisible by `n_head`

**Problem:** A `ValidationError` appears saying n_embd is not divisible by n_head.

**Cause:** The number of attention heads must evenly divide the embedding dimension. Each head gets `n_embd / n_head` dimensions.

**Fix:** Use compatible values in `config/model_config.json`:

| `n_embd` | `n_head` | `head_dim` |
|---|---|---|
| 512 | 8 | 64 |
| 384 | 6 | 64 |
| 768 | 12 | 64 |
| 256 | 4 | 64 |

---

### Sequence Length Exceeds Block Size

**Problem:** `python main.py --check-attention` raises a `ModelShapeError` about sequence length exceeding block size.

**Cause:** The input sequence length `T` is greater than `block_size` from the config.

**Fix:**
- Reduce the input sequence length in your usage code.
- Or increase `block_size` in `config/model_config.json` (be aware this increases memory usage).

---

### SDPA Backend Requested but Unavailable

**Problem:** A `ValidationError` says SDPA is requested but not available.

**Cause:** The installed PyTorch version is older than 2.0 and does not include `F.scaled_dot_product_attention`.

**Fix:**
1. Set the backend to manual in `config/model_config.json`:
   ```json
   "attention_backend": "manual"
   ```
2. Or upgrade to PyTorch ≥ 2.0: https://pytorch.org/get-started/locally/

---

### Manual Attention Is Slow

**Problem:** Training with `"attention_backend": "manual"` is noticeably slower than expected.

**Cause:** The manual path computes an explicit `[T, T]` attention matrix, which scales quadratically. The PyTorch SDPA path uses hardware-fused kernels.

**Fix:** Set `"attention_backend": "auto"` in `config/model_config.json` to allow PyTorch to use its optimised SDPA when available.

---

### NaN or Inf in Attention Output

**Problem:** `python main.py --check-attention` reports `Contains NaN: True` or `Contains Inf: True`.

**Cause:** Possible causes include: bad random input values, dtype overflow, or a masking issue.

**Fix:**
1. Run:
   ```bash
   python main.py --check-attention
   ```
2. Verify `config/model_config.json` has valid values (especially `dropout` in [0, 1)).
3. Make sure you are using PyTorch ≥ 2.0 with `float32` tensors.

---

### Full Model Not Available Yet

**Problem:** You want to run a full forward pass or start training, but the model is not complete.

**Cause:** Step 10 only implements causal self-attention. The full model is assembled in later steps.

**What to do:**
- Step 11 adds the Transformer MLP and Block.
- Step 12 will add the full LocalForgeSLM model, forward pass, and loss.
- Phase 4 will add the training loop.

---

## Transformer Block Problems

### PyTorch Not Installed

**Problem:** `python main.py --check-blocks` fails saying PyTorch is not installed.

**Fix:**
```bash
pip install -r requirements.txt
```

---

### MLP Output Shape Does Not Match Input Shape

**Problem:** An assertion or `ModelShapeError` is raised inside the MLP.

**Cause:** Incorrect hidden or output projection size.

**Fix:** Verify the MLP linear layers are correctly sized:
- First projection: `n_embd → mlp_ratio * n_embd`
- Second projection: `mlp_ratio * n_embd → n_embd`

These are set automatically from `config/model_config.json` — check `n_embd` and `mlp_ratio`.

---

### Transformer Block Output Shape Does Not Match Input Shape

**Problem:** A `ModelShapeError` is raised at the end of a Transformer block forward pass.

**Cause:** Attention or MLP changed the tensor shape incorrectly.

**Fix:** Verify:
- `CausalSelfAttention` output shape is `[B, T, C]`
- `MLP` output shape is `[B, T, C]`
- Residual additions use tensors with matching shapes

---

### LayerNorm Error

**Problem:** An error occurs during `LayerNorm` inside a Transformer block.

**Cause:** The input channel dimension does not equal `n_embd`.

**Fix:** Confirm that the input tensor has shape `[B, T, n_embd]`. The channel dimension `C` must match `config.n_embd`.

---

### NaN or Inf in Block Output

**Problem:** `python main.py --check-blocks` reports `Contains NaN: True` or `Contains Inf: True`.

**Cause:** Bad input tensor values, invalid config, or attention instability.

**Fix:**
```bash
python main.py --check-blocks
```
Confirm dropout is in `[0, 1)` and all model dimensions are valid integers > 0.

---

### Sequence Length Exceeds Block Size

**Problem:** A `ModelShapeError` says sequence length exceeds `block_size`.

**Cause:** The input tensor has `T > config.block_size`.

**Fix:**
- Reduce the input sequence length, or
- Increase `block_size` in `config/model_config.json` (increases memory usage)

---

### Full Model Still Not Available

**Problem:** You want to run a complete language model forward pass but the model is not assembled.

**Cause:** Step 11 only implements MLP and Transformer block. The full model is assembled in Phase 3, Step 12.

**What to do:**
- Step 12 will add: `LocalForgeSLM`, token embeddings, positional embeddings, full forward pass, and cross-entropy loss.
- Phase 4 will add the training loop.

---

## Full Model Forward Pass Problems

### PyTorch Not Installed

**Problem:** `python main.py --check-full-model` fails saying PyTorch is not installed.

**Fix:**
```bash
pip install -r requirements.txt
```

---

### Token ID Out of Range

**Problem:** A `ModelShapeError` says a token ID exceeds `vocab_size`.

**Cause:** Your input contains a token ID `>= vocab_size`, which would cause an embedding table lookup failure.

**Fix:** Regenerate the tokenizer and shards to ensure consistency:
```bash
python main.py --mode prepare-data
```

---

### Sequence Length Exceeds Block Size

**Problem:** A `ModelShapeError` says the sequence length exceeds `block_size`.

**Cause:** The input has more tokens than the configured context window.

**Fix:**
- Reduce the input length, or
- Increase `block_size` in `config/model_config.json` (increases memory usage)

---

### Logits Shape Mismatch

**Problem:** The logits tensor has an unexpected shape.

**Cause:** A dimension mismatch in the embedding table, block stack, final LayerNorm, or LM head.

**Fix:** Verify:
- Token embedding outputs `[B, T, n_embd]`
- All Transformer blocks preserve `[B, T, n_embd]`
- LM head outputs `[B, T, vocab_size]`

---

### Loss Is NaN or Inf

**Problem:** `python main.py --check-full-model` reports non-finite loss.

**Cause:** Invalid logits, bad target IDs, or numerical instability.

**Fix:**
1. Run:
   ```bash
   python main.py --check-full-model
   ```
2. Confirm all token IDs are in `[0, vocab_size)`.
3. Confirm `dropout` in `config/model_config.json` is in `[0.0, 1.0)`.
4. Confirm all model dimensions are valid positive integers.

---

### Exact Parameter Count Outside Allowed Range

**Problem:** The exact trainable parameter count is outside `[min_parameter_count, max_parameter_count]`.

**Cause:** The model config produces a model that is too large or too small.

**Fix:** Adjust in `config/model_config.json`:
- `n_layer` — number of Transformer blocks
- `n_embd` — embedding dimension
- `n_head` — attention heads
- `vocab_size` — vocabulary size
- `block_size` — context window

---

### Training Still Not Available

**Problem:** You want to start training but there is no training loop.

**Cause:** Step 12 completes the model architecture only.

**What to do:**
- Phase 4, Step 13: Training setup
- Phase 4, Step 14: Training loop
- Phase 4, Step 15: Validation loop
- Phase 4, Step 16: Checkpoint saving and resume

---

## Training Setup Problems

These problems apply to `python main.py --check-training-setup` and `python main.py --mode train`.

---

### PyTorch Not Installed

**Problem:** The training setup check fails with a `ValidationError` saying PyTorch is not installed.

**Fix:**
```bash
pip install -r requirements.txt
```

For GPU support, install the correct PyTorch build first:
https://pytorch.org/get-started/locally/

---

### Vocabulary Size Mismatch

**Problem:** A `DataPipelineError` appears saying `vocab_size` in the shard metadata does not match `model_config.json`.

**Cause:** The tokenizer was retrained or `vocab_size` was changed in `model_config.json` after shards were generated.

**Fix:** Regenerate the data pipeline to make shards consistent with the current config:
```bash
python main.py --mode prepare-data
```
Then retry the training setup check.

---

### Block Size Mismatch

**Problem:** A `DataPipelineError` appears saying the shard's `block_size` is smaller than the model's `block_size`.

**Cause:** `model_config.json` has a larger `block_size` than the shards were generated with.

**Fix:** Either:
- Regenerate shards with the new `block_size` (run `python main.py --mode prepare-data`), or
- Reduce `block_size` in `config/model_config.json` to be `<=` the shard's block size.

---

### Shards Not Found

**Problem:** The training setup check raises a `DataPipelineError` saying shard files do not exist.

**Cause:** The data pipeline has not been run yet, or the `data/shards/` folder was deleted.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Training Config Field Missing or Invalid

**Problem:** A `ValidationError` appears saying a required field in `train_config.json` is missing or has an invalid value.

**Common causes:**
- `batch_size` or `max_iters` is 0 or negative
- `learning_rate` is 0 or negative
- `min_learning_rate` is greater than `learning_rate`
- A field was accidentally deleted from the JSON

**Fix:** Open `config/train_config.json` and verify the field. Refer to the defaults:

| Field | Valid Range | Default |
|---|---|---|
| `batch_size` | integer > 0 | 8 |
| `gradient_accumulation_steps` | integer > 0 | 4 |
| `learning_rate` | float > 0 | 0.0003 |
| `min_learning_rate` | float > 0, <= lr | 0.00003 |
| `max_iters` | integer > 0 | 5000 |
| `eval_interval` | integer > 0 | 250 |
| `eval_iters` | integer > 0 | 50 |
| `grad_clip` | float >= 0 | 1.0 |
| `beta1` | float in (0, 1) | 0.9 |
| `beta2` | float in (0, 1) | 0.95 |

---

### AMP Errors on CPU

**Problem:** Automatic Mixed Precision is causing errors or warnings on a CPU machine.

**What this means:** AMP is automatically disabled when the device is CPU. No action is needed — this is the expected behaviour.

If you want to explicitly disable AMP regardless of device, set in `config/train_config.json`:
```json
"use_amp": false
```

---

### torch.compile Fails

**Problem:** The training setup check reports a `torch.compile` warning and continues with the uncompiled model.

**What this means:** `torch.compile` requires PyTorch ≥ 2.0 and a compatible backend. If compilation fails, the setup continues with the original uncompiled model — this is safe and intentional.

**Fix:** Either:
- Upgrade to PyTorch ≥ 2.0
- Disable compilation in `config/train_config.json`:
  ```json
  "compile_model": false
  ```

---

### Forward Check Loss Is Non-Finite

**Problem:** The training setup check raises a `ModelShapeError` saying the forward-only check produced a non-finite loss (NaN or Inf).

**Cause:** Invalid model weights, bad tensor dtype, or device mismatch.

**Fix:**
1. Confirm `config/model_config.json` values are valid (especially `dropout`, `n_embd`, `n_head`)
2. Confirm the data shards were generated correctly:
   ```bash
   python main.py --mode prepare-data
   ```
3. Run the full model check to isolate the issue:
   ```bash
   python main.py --check-full-model
   ```

---

### CUDA Out of Memory

**Problem:** A CUDA out-of-memory error occurs during the training setup check.

**Cause:** The model or batch size is too large for your GPU's VRAM.

**Fix:**
- Reduce `batch_size` in `config/train_config.json`
- Reduce `block_size` in `config/model_config.json`
- Reduce `n_embd`, `n_layer`, or `n_head` in `config/model_config.json`
- Enable gradient accumulation and reduce the per-step micro-batch:
  increase `gradient_accumulation_steps` while decreasing `batch_size`

---

### Training Loop Not Yet Available

**Problem:** The training setup check passes but nothing trains.

**What this means:** This applied to Step 13 only. In Step 14, `python main.py --mode train` now runs the real training loop. If you are still seeing a "Coming Soon" message, make sure you have the latest `src/train.py` and `main.py`.

---

## Training Loop Problems

These problems apply to `python main.py --mode train` and `python -m src.train`.

---

### Loss Becomes NaN or Inf

**Problem:** Training stops with a `ValidationError` saying loss became NaN or Inf.

**Cause:**
- Learning rate is too high
- Bad or corrupt training data
- Invalid model config (e.g. dropout too high)
- Unstable gradients

**Fix:**
1. Reduce `learning_rate` in `config/train_config.json` (try halving it)
2. Keep `grad_clip` enabled (default: 1.0)
3. Run the model check to confirm the model is stable before training:
   ```bash
   python main.py --check-full-model
   python main.py --check-training-setup
   ```
4. Run a short smoke test:
   ```bash
   python main.py --mode train --train-iters 2
   ```

---

### Out of Memory (CUDA OOM)

**Problem:** A CUDA out-of-memory error occurs during the training loop.

**Cause:** `batch_size`, `block_size`, or model size is too large for your GPU's VRAM.

**Fix:**

| Action | Config file | Field |
|---|---|---|
| Reduce micro-batch size | `train_config.json` | `batch_size` (e.g. 4 or 2) |
| Increase accumulation to compensate | `train_config.json` | `gradient_accumulation_steps` |
| Reduce context window | `model_config.json` | `block_size` (e.g. 128) |
| Reduce model width | `model_config.json` | `n_embd` (e.g. 256) |
| Reduce model depth | `model_config.json` | `n_layer` (e.g. 4) |

---

### Training Is Very Slow

**Problem:** Training iterations take a long time.

**Cause:** CPU fallback is active, or the model is large relative to available hardware.

**Fix:**
1. Check what device is being used:
   ```bash
   python main.py --device
   ```
2. If a CUDA GPU is available, install the CUDA-enabled PyTorch build
3. For testing, reduce the model size in `config/model_config.json`
4. CPU training works correctly — it is just slower for larger models

---

### No Validation Loss Appears

**Problem:** The training log and console show no validation loss.

**What this means:** This is expected in Step 14. The validation loop is not implemented until Phase 4, Step 15.

---

### No Checkpoint Appears

**Problem:** After training, no `best.pt`, `latest.pt`, or `.safetensors` files appear.

**What this means:** This is expected in Step 14. Checkpoint saving is not implemented until Phase 4, Step 16.

---

### Train Log Not Created

**Problem:** `logs/train_log.jsonl` was not created after training.

**Fix:**
1. Run a short test:
   ```bash
   python main.py --mode train --train-iters 2
   ```
2. Check that `logs/` folder exists inside `ForgeMind-Studio/`
3. Check `train_log_path` in `config/train_config.json` — must be a relative path like `"logs/train_log.jsonl"`

---

### Keyboard Interrupt Stopped Training

**Problem:** You pressed Ctrl+C and training stopped.

**What this means:** This is safe. The loop catches `KeyboardInterrupt` cleanly. No checkpoint is saved in Step 14 — that comes in Step 16.

---

### CUDA AMP Error

**Problem:** An error occurs related to autocast or GradScaler during training.

**Fix:** Disable AMP in `config/train_config.json`:
```json
"use_amp": false
```

---

### `--mode train` Runs Too Long

**Problem:** `python main.py --mode train` is training for too long.

**Fix:** Use the `--train-iters` flag for a smoke run:
```bash
python main.py --mode train --train-iters 2
```

---

## Validation Loop Problems

These problems apply to `python main.py --check-validation`, `python -m src.train --validate-only`, and the validation that runs during `python main.py --mode train`.

---

### Validation Loss Is NaN or Inf

**Problem:** Validation raises a `ValidationError` saying val loss became NaN or Inf.

**Cause:**
- Invalid or corrupt token data
- Token ID out of vocabulary range
- Learning rate too high causing model instability
- Model weights already diverged during training

**Fix:**
1. Run the model check before training:
   ```bash
   python main.py --check-full-model
   python main.py --check-training-setup
   python main.py --check-validation
   ```
2. Reduce `learning_rate` in `config/train_config.json`
3. Reduce `batch_size` and increase `gradient_accumulation_steps` to compensate
4. If data may be corrupt, regenerate it:
   ```bash
   python main.py --mode prepare-data
   ```

---

### Validation Is Very Slow

**Problem:** Validation evaluation takes a long time.

**Cause:**
- `eval_iters` is set high (default: 50)
- CPU fallback is active
- Model is large

**Fix:**
- Reduce `eval_iters` in `config/train_config.json` (e.g. 10 for testing)
- Reduce model size: lower `n_embd`, `n_layer` in `config/model_config.json`
- Check active device:
  ```bash
  python main.py --device
  ```

---

### Validation Runs Too Often

**Problem:** Validation is triggered on almost every training step, slowing training down.

**Cause:** `eval_interval` is set too small.

**Fix:** Increase `eval_interval` in `config/train_config.json`:
```json
"eval_interval": 250
```

---

### Overfitting Warning Appears

**Problem:** The console prints an overfitting warning during validation.

**Cause:** Validation loss is significantly higher than training loss — the model may be memorising training data rather than generalising.

**This is a warning only — training continues normally.**

**Fix options:**
- Add more diverse data to `data/input/` and regenerate shards
- Reduce model size (`n_embd`, `n_layer`) in `config/model_config.json`
- Increase `dropout` slightly in `config/model_config.json` (e.g. 0.1 → 0.15)
- Train for fewer iterations
- Check whether the validation split is too different from the training split

To disable the warning entirely:
```json
"overfitting_warning_enabled": false
```

---

### No Validation Appears During Short Smoke Run

**Problem:** Running `python main.py --mode train --train-iters 2` shows no validation output.

**Cause:** `eval_interval` in `config/train_config.json` is larger than 2.

**What this means:** Step 15 always runs a final validation at the last training iteration, so validation should appear at the end of a 2-iteration run regardless of `eval_interval`.

If it is still missing, run the standalone check:
```bash
python main.py --check-validation
```

---

### No Checkpoint Appears After Training

**Problem:** After training with validation, no `best.pt`, `latest.pt`, or `.safetensors` files appear in `checkpoints/`.

**What this means:** This is expected in Step 15. Checkpoint saving is not implemented until Phase 4, Step 16.

---

### Validation Check Trains the Model

**Problem:** `python main.py --check-validation` appears to be doing training updates.

**What this means:** This should not happen. `run_validation_check()` must only call `estimate_split_loss()` under `torch.no_grad()`. It must not call `backward()` or `optimizer.step()`.

**Fix:** If you see this, it is a bug. Run:
```bash
python main.py --check-training-setup
```
to confirm the setup is clean, then report the issue.

---

### Validation Uses Train Split by Mistake

**Problem:** You notice the "validation loss" is identical to the "train loss estimate" every evaluation.

**Cause:** A split routing bug — both estimates are using `"train"` batches.

**Fix:** In `src/train.py`, confirm `estimate_split_loss` is called with:
- `split="train"` for the train loss estimate
- `split="val"` for the validation loss

These are set correctly in `run_validation_evaluation()` — if you modified that function, check the `split=` arguments.


---

## Checkpoint and Resume Problems

---

### `latest.pt` Missing

**Problem:** `checkpoints/latest.pt` does not exist after running.

**Cause:** Training has not reached a checkpoint save point, or it failed before the first validation/final iteration.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### `best.pt` Missing

**Problem:** `checkpoints/best.pt` does not exist.

**Cause:** No validation evaluation has been run yet. Best checkpoint saves only after validation confirms an improvement.

**Fix:**
```bash
python main.py --check-validation
python main.py --mode train --train-iters 2
```

---

### Resume Checkpoint Missing

**Problem:** `--resume-training` or `resume_from_checkpoint: true` fails because the configured file does not exist.

**Fix:** Train first to create a checkpoint:
```bash
python main.py --mode train --train-iters 2
```
Or disable resume in `config/train_config.json`:
```json
"resume_from_checkpoint": false
```

---

### Optimizer State Fails to Load

**Problem:** Resume raises a `CheckpointError` about loading optimizer state.

**Cause:** Model config changed after the checkpoint was saved (different `n_embd`, `n_layer`, etc.).

**Fix:** Restore the original model config, or start fresh training by disabling resume.

---

### Model State Fails to Load

**Problem:** Resume raises a `CheckpointError` about loading model weights.

**Cause:** Architecture changed between checkpoint and resume (different `vocab_size`, `n_layer`, `n_head`, `n_embd`).

**Fix:** Do not change architecture fields between a checkpoint and its resume.

---

### Safetensors File Missing

**Problem:** `checkpoints/latest.safetensors` was not created.

**Cause:** `save_safetensors_if_available` is `false`, or the `safetensors` package is not installed.

**Fix:** This is not fatal. Full resume uses `.pt`. To enable safetensors export:
```json
"save_safetensors_if_available": true
```
Then install the package:
```bash
pip install -r requirements.txt
```

---

### `--resume-training --train-iters 4` Does Nothing

**Problem:** Resume completes immediately with a "nothing to train" message.

**Cause:** The checkpoint iteration is already at or beyond 4.

**Fix:** Use a larger target iteration:
```bash
python main.py --resume-training --train-iters 20
```

---

### Training Resumes from Wrong Checkpoint

**Problem:** Resume loads a different checkpoint than expected.

**Fix:** Check `resume_checkpoint_path` in `config/train_config.json`:
```json
"resume_checkpoint_path": "checkpoints/latest.pt"
```

---

### Inference Still Unavailable

**Problem:** Phase 4 Step 16 is complete but there is no way to generate text.

**What this means:** Phase 4 completes the training engine only. Inference sampling begins in Phase 5.


---

## Inference Setup Problems

These problems apply to `python main.py --check-inference`, `python main.py --mode sample`, and `python -m src.inference`.

---

### Checkpoint File Missing

**Problem:** Inference fails with a `CheckpointError` saying the checkpoint file was not found.

**Cause:** The model has not been trained yet, or `checkpoint_path` in `config/sample_config.json` points to a file that does not exist.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```
Then retry:
```bash
python main.py --check-inference
```

---

### Tokenizer File Missing

**Problem:** Inference fails with an error saying the tokenizer file was not found.

**Cause:** The data preparation pipeline has not been run yet.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Model State Has Missing Keys

**Problem:** A `CheckpointError` lists keys that are present in the model but missing from the checkpoint.

**Cause:** The checkpoint was saved with a different model architecture than the current `config/model_config.json`.

**Fix:** Restore the original model config used during training, or retrain with the current config:
```bash
python main.py --mode train --train-iters 2
```

---

### Model State Has Unexpected Keys

**Problem:** A `CheckpointError` lists keys from the checkpoint that are not in the current model.

**Cause:** The checkpoint was saved from a different architecture version or wrapper.

**Fix:** Use a matching ForgeMind Studio checkpoint. Avoid changing architecture fields (`vocab_size`, `n_layer`, `n_head`, `n_embd`) between training and inference.

---

### Safetensors Loading Fails

**Problem:** Inference with a `.safetensors` checkpoint raises a `CheckpointError`.

**Cause:** The `safetensors` package is not installed, or the file is corrupt.

**Fix:** Use a `.pt` checkpoint instead:
```json
"checkpoint_path": "checkpoints/latest.pt"
```
Or install dependencies:
```bash
pip install -r requirements.txt
```

---

### Prompt Token IDs Out of Range

**Problem:** A `ValidationError` says a token ID is >= `vocab_size`.

**Cause:** The tokenizer and model vocab sizes do not match — they were generated with different settings.

**Fix:** Regenerate data and retrain:
```bash
python main.py --mode prepare-data
python main.py --mode train --train-iters 2
```

---

### Prompt Is Longer Than Block Size

**Problem:** A `ModelShapeError` says the prompt exceeds the context window.

**Cause:** The encoded prompt has more tokens than `block_size` in `config/model_config.json`, and cropping is disabled.

**Fix:** Enable cropping in `config/sample_config.json`:
```json
"context_window_crop": true
```
Or use a shorter prompt.

---

### CUDA Requested but CPU Used

**Problem:** You set `device_preference: "cuda"` but inference runs on CPU.

**Cause:** CUDA is unavailable, or PyTorch was installed as a CPU-only build.

**Fix:** CPU fallback is safe for inference. To use CUDA, install the CUDA-enabled PyTorch build from https://pytorch.org/get-started/locally/

---

### No Text Is Generated

**Problem:** The inference check passes but no text appears.

**What this means:** This is expected in Step 17. The check verifies model loading and logits, but does not generate tokens.

**Fix:** Continue to Phase 5, Step 18 for autoregressive text generation.


---

## Basic Generation Problems

These problems apply to `python main.py --generate`, `python main.py --mode sample`, and `python -m src.inference`.

---

### No Generated Text Appears

**Problem:** Generation completes but produces zero tokens.

**Cause:**
- EOS was generated as the very first token
- `max_new_tokens` is too small
- The prompt produced unexpected token IDs

**Fix:**
- Increase `max_new_tokens` in `config/sample_config.json` (e.g. 200)
- Try a different prompt
- Train for more iterations:
  ```bash
  python main.py --mode train
  ```

---

### Generated Text Is Repetitive

**Problem:** The output keeps repeating the same word or phrase.

**Cause:** Greedy decoding always picks the highest-logit token, which naturally leads to repetition. The model may also be undertrained or data may be small.

**Fix:** This is expected with greedy decoding. Temperature, top-k, and top-p sampling (Step 19) add diversity. For now, try training longer or with more data.

---

### Generated Text Is Random or Nonsensical

**Problem:** The output makes no sense.

**Cause:** Model is undertrained, dataset is tiny, or the tokenizer vocabulary is weak.

**Fix:**
```bash
python main.py --mode train
```
Train for more iterations (increase `max_iters` in `config/train_config.json`), then retry:
```bash
python main.py --generate
```

---

### Checkpoint File Missing During Generation

**Problem:** Generation fails because the checkpoint file does not exist.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### Tokenizer File Missing During Generation

**Problem:** Generation fails because the tokenizer was not found.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Prompt Exceeds Block Size

**Problem:** A `ModelShapeError` says the prompt is too long for the context window.

**Fix:** Enable context cropping in `config/sample_config.json`:
```json
"context_window_crop": true
```
Or use a shorter prompt.

---

### Token ID Out of Range During Generation

**Problem:** A `ValidationError` says a generated token ID is out of range.

**Cause:** The tokenizer and model `vocab_size` are mismatched.

**Fix:**
```bash
python main.py --mode prepare-data
python main.py --mode train --train-iters 2
```

---

### `--check-inference` Generates Text by Mistake

**Problem:** Running `python main.py --check-inference` produces generated text output.

**What this means:** This is a bug. `run_inference_setup_check()` must not call any generation functions.

**Fix:** Confirm that `--check-inference` only calls `run_inference_setup_check()` in `main.py`, not `run_basic_generation()`.

---

### Output Is Not Streaming

**Problem:** The full text appears at once instead of word by word.

**What this means:** Streaming output is not implemented until Step 19. This is expected in Step 18.


---

## Sampling Problems

---

### Output Is Too Repetitive

**Cause:** Temperature is too low, top-k is too small, or the model is undertrained.

**Fix:**
- Increase `temperature` (e.g. 0.8 → 1.0)
- Increase `top_k` (e.g. 20 → 50)
- Increase `top_p` (e.g. 0.8 → 0.95)
- Set `repetition_penalty` to 1.05 or 1.1
- Train for more iterations

---

### Output Is Too Random

**Cause:** Temperature is too high, or top-k/top-p is too permissive.

**Fix:**
- Lower `temperature` (e.g. 1.2 → 0.8)
- Reduce `top_k` (e.g. 200 → 50)
- Reduce `top_p` (e.g. 1.0 → 0.9)
- Train longer for more coherent outputs

---

### Sampling Fails: Probabilities Contain NaN

**Cause:** Invalid logits, unstable checkpoint, or extreme sampling settings.

**Fix:**
```bash
python main.py --check-inference
python main.py --check-full-model
```
Also try:
- Lower `temperature` (e.g. 0.5)
- Set `top_p` to 0.9, `top_k` to 50
- Retrain from a stable checkpoint

---

### All Logits Were Filtered Out

**Problem:** A `ValidationError` says all candidate logits are -inf.

**Cause:** Top-k/top-p filtering became too restrictive.

**Fix:**
- Increase `top_k` (or set to `null` to disable)
- Increase `top_p` (set to 1.0 to disable nucleus filtering)

---

### Same Prompt Gives Different Output Every Time

**Cause:** Sampling is inherently random. Seed or hardware may vary.

**Fix:** Set `random_seed` in `config/sample_config.json` to a fixed value. Use the same checkpoint and config.

---

### Output Is the Same Every Time

**Cause:** Fixed random seed + low temperature + restrictive top-k/top-p + undertrained model.

**Fix:**
- Change `random_seed`
- Increase `temperature`
- Increase `top_k` or `top_p`
- Train longer

---

### Generated Text Quality Is Poor

**Cause:** Tiny dataset, too few training iterations, small model, or early checkpoint.

**Fix:**
```bash
python main.py --mode train --train-iters 100
python main.py --generate
```

---

### Streaming Does Not Happen

**What this means:** Streaming output is not implemented in Step 19. This is expected.

---

### Interactive Mode Does Not Start

**What this means:** Interactive prompt mode is not implemented yet. It arrives in Step 20.


---

## Streaming and Interactive Mode Problems

---

### Streaming Output Does Not Appear Progressively

**Cause:** `stream_output` is `false`, or the terminal buffers output.

**Fix:** Set in `config/sample_config.json`:
```json
"stream_output": true
```

---

### Output Is Too Slow

**Cause:** `typewriter_delay_seconds` is set too high, or CPU inference is slow.

**Fix:**
```json
"typewriter_delay_seconds": 0.0
```
Use a smaller model or CUDA if available.

---

### Interactive Mode Exits After Empty Prompts

**Cause:** Three consecutive empty prompts were entered, which triggers the empty input limit.

**Fix:** Type a real prompt, or use `/help` to see commands.

---

### `/exit` Does Not Work

**Cause:** The command may not be typed exactly as `/exit` or `/quit`.

**Fix:** Type `/exit` or `/quit` (with the `/` prefix) and press Enter.

---

### Interactive Mode Appears to Remember Previous Prompts

**Cause:** Bug — each prompt must be standalone with no history injection.

**What this means:** Step 20 must treat each prompt as a fresh generation. No previous prompts or generated answers should be prepended.

---

### Generated Text Quality Is Poor in Interactive Mode

**Cause:** Same causes as other generation problems — tiny dataset, few training iterations, small model.

**Fix:**
```bash
python main.py --mode train --train-iters 100
python main.py --interactive
```

---

### Ctrl+C Shows Ugly Traceback

**Cause:** `KeyboardInterrupt` not handled inside the interactive loop.

**Fix:** `run_interactive_prompt_mode()` catches `KeyboardInterrupt` and exits cleanly. If you see a raw traceback, it means the exception escaped the handler — report this as a bug.

---

### `--check-inference` Generates Text

**Cause:** Bug — setup check accidentally calls generation.

**Fix:** `run_inference_setup_check()` must remain setup-only and must not call any generation or interactive functions.

---

### Chat Memory Is Missing

**Cause:** Chat memory is not implemented in Step 20.

**What this means:** This is expected. Each prompt is standalone. Multi-turn conversation history and memory are separate future features.


---

## Dashboard Problems

---

### Dashboard Says Config Is Missing

**Cause:** Config files were not created or were deleted.

**Fix:** Restore:
- `config/data_config.json`
- `config/model_config.json`
- `config/train_config.json`
- `config/sample_config.json`

---

### Dashboard Says Tokenizer or Shards Are Missing

**Cause:** Data pipeline was not run.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Dashboard Says Checkpoint Is Missing

**Cause:** Training has not created checkpoints yet.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### Dashboard Says Training Log Is Missing

**Cause:** Training has not started yet.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### Dashboard Says Inference Module Cannot Import

**Cause:** Inference step may be incomplete or a dependency is missing.

**Fix:**
```bash
python main.py --check-inference
```

---

### Dashboard Does Not Repair Anything

**What this means:** Step 21 is read-only. Follow the recommended next actions shown in the dashboard output.

---

### Dashboard Is Slow

**Cause:** It may be scanning file statuses and importing modules.

**Fix:** The dashboard should remain lightweight. If it is unusually slow, check for import errors in `src/` modules. The dashboard does not load checkpoint payloads in Step 21.


---

## Deep Health Check Problems

---

### Config Health Check Fails

**Cause:** Missing field, invalid JSON, or absolute path used.

**Fix:** Restore the required config file. Check JSON syntax. Avoid absolute paths in config values.

---

### Vocab Size Mismatch

**Cause:** data_config, model_config, tokenizer, or shard metadata disagree on vocab_size.

**Fix:**
```bash
python main.py --mode prepare-data
python main.py --mode train --train-iters 2
```

---

### Binary Shard Check Fails

**Cause:** `.bin` files are missing, corrupted, wrong dtype, or metadata does not match.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Checkpoint Payload Check Fails

**Cause:** Checkpoint is corrupted or model config changed after training.

**Fix:** Restore the config used during training, or retrain from scratch.

---

### Training Log Has Invalid JSONL Lines

**Cause:** Log file was manually edited or interrupted mid-write.

**Fix:** Review `logs/train_log.jsonl`. Do not manually edit logs unless necessary.

---

### Inference Readiness Fails

**Cause:** sample checkpoint path, tokenizer path, prompt, or sampling values are invalid.

**Fix:**
```bash
python main.py --check-inference
```

---

### Health Check Does Not Repair Anything

**What this means:** Step 22 is read-only. Follow the recommended next actions printed by the health check output.


---

## Safe Repair Plan Problems

---

### Repair Plan Shows Many Issues

**Cause:** Earlier setup steps may not have been run, or config/data artifacts are missing.

**Fix:** Start with the highest-priority suggestions. After each major fix, run:
```bash
python main.py --repair-plan
```

---

### Repair Plan Recommends `prepare-data`

**Cause:** Tokenizer, shards, or metadata are missing or inconsistent.

**Fix:**
```bash
python main.py --mode prepare-data
```

---

### Repair Plan Recommends Training

**Cause:** Checkpoints or logs are missing.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### Repair Plan Recommends Manual Config Edits

**Cause:** Config JSON is invalid, missing fields, or paths are unsafe.

**Fix:** Open the config file manually. Make a backup before editing. Use relative paths. Then run:
```bash
python main.py --health-check
```

---

### Repair Plan Does Not Fix Anything

**What this means:** Step 23 is read-only by design. Copy the suggested command or follow manual steps yourself. Automatic repair execution is a future feature.

---

### Suggested Command Fails

**Cause:** There may be a deeper dependency, config, or data issue.

**Fix:** Run:
```bash
python main.py --health-check
python main.py --repair-plan
```
Then follow the next highest-priority suggestion.

---

### Repair Plan Recommends Dependency Install

**Cause:** PyTorch, NumPy, tokenizers, or safetensors may be missing.

**Fix:** Activate the correct virtual environment, then:
```bash
pip install -r requirements.txt
```


---

## Diagnostics Export Problems

---

### Export Folder Is Missing

**Cause:** Export has not been run yet.

**Fix:**
```bash
python main.py --export-diagnostics
```

---

### JSON Export Is Missing

**Cause:** Export format was set to `markdown` only.

**Fix:**
```bash
python main.py --export-diagnostics --export-format json
```

---

### Markdown Export Is Missing

**Cause:** Export format was set to `json` only.

**Fix:**
```bash
python main.py --export-diagnostics --export-format markdown
```

---

### Export Creates No Files

**Cause:** Export command failed before writing, permissions issue, or invalid output directory.

**Fix:** Check terminal error. Confirm the project folder is writable. Then run:
```bash
python main.py --dashboard
python main.py --health-check
python main.py --export-diagnostics
```

---

### Report Does Not Include Model Weights or Raw Data

**What this means:** This is intentional. Reports contain only diagnostics metadata, status checks, and repair suggestions — never raw model tensors, checkpoint state dicts, binary shard contents, or raw training data.

---

### Export Does Not Repair Anything

**What this means:** Export is reporting only. Use:
```bash
python main.py --repair-plan
```
and manually follow the safe suggestions.


---

## Test Suite Problems

---

### pytest Is Not Installed

**Fix:**
```bash
pip install -r requirements.txt
```

---

### Artifact Tests Are Skipped

**Cause:** Tokenizer, shards, or checkpoints do not exist yet — normal on a fresh clone.

**Fix:** Create artifacts first:
```bash
python main.py --mode prepare-data
python main.py --mode train --train-iters 2
```

---

### Tiny Model Test Fails

**Cause:** Model forward pass or shape validation broke.

**Fix:**
```bash
python main.py --check-full-model
```

---

### CLI Smoke Test Hangs

**Cause:** A tested command became interactive or long-running.

**Fix:** CLI smoke tests must only call `--help`, `--status`, `--dashboard`, `--check-config`, `--device`, `--version`. Never include training or generation in smoke tests.

---

### Tests Modify Project Files

**Cause:** A test used real project paths instead of `tmp_path`.

**Fix:** Update the test to use pytest's `tmp_path` fixture.

---

### GPU-Related Test Failure

**Cause:** Test accidentally requires CUDA or MPS.

**Fix:** Tests must run on CPU. Skip GPU-specific checks unless hardware is explicitly available.


---

## CLI and Error Handling Problems

---

### Raw Traceback Appears

**Cause:** `--debug` was used, or an unexpected unhandled error occurred.

**Fix:** Run without `--debug` for a clean message. If traceback appears without `--debug`, it is a bug.

---

### "Please run one main action at a time"

**Cause:** Multiple primary commands were used together.

**Fix:** Run them separately:
```bash
python main.py --dashboard
python main.py --health-check
```

---

### `--train-iters` Rejected

**Cause:** It was used without `--mode train` or `--resume-training`.

**Fix:**
```bash
python main.py --mode train --train-iters 2
```

---

### Interactive Mode Rejected

**Cause:** Command was launched in a non-interactive terminal (e.g. piped stdin, CI environment).

**Fix:** Use `--generate` for one-shot generation, or run `--interactive` in a real terminal.

---

### Missing Tokenizer / Checkpoint

**Tokenizer:** Run `python main.py --mode prepare-data`

**Checkpoint:** Run `python main.py --mode train --train-iters 2`

---

### Invalid Mode

**Fix:** `python main.py --help`

Valid modes: `prepare-data`, `train`, `sample`, `diagnostics`


---

## Release Prep Problems

---

### Release Prep Says Docs Are Missing

**Fix:** Create missing docs, then run:
```bash
python main.py --release-prep
```

---

### Release Prep Warns About Runtime Artifacts

**Cause:** Local data, checkpoints, logs, or reports exist.

**Fix:** Review them before any public distribution. Do not share private data or private checkpoints.

---

### Release Prep Says Tests Are Missing

**Fix:**
```bash
python main.py --run-tests --smoke-tests
```
Restore missing test files if needed.

---

### Release Prep Does Not Build a Package

**What this means:** Step 27 is documentation and preparation only. Packaging build is a future step.
