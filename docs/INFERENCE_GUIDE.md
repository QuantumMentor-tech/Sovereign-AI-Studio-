# ForgeMind Studio — Inference Guide

> **Status:** Phase 5, Step 20 — Streaming output and interactive prompt mode active. Phase 5 complete.
> Chat memory and conversation history are separate future features.

---

## Phase 5, Step 17 — Inference Setup Check

This step proves the trained model can be loaded from a checkpoint and can process a prompt locally. It does not generate new text.

### Prerequisites

Before running inference, these steps must be complete:

```bash
python main.py --mode prepare-data          # trains tokenizer, creates shards
python main.py --mode train --train-iters 2 # creates a checkpoint
python main.py --check-checkpoints          # verify checkpoint config
```

### Run the inference setup check

```bash
# Dedicated flag
python main.py --check-inference

# Via mode
python main.py --mode sample

# Direct module
python -m src.inference
```

### What the check verifies

1. `config/sample_config.json` is valid (all fields present and correct)
2. The tokenizer file exists at the configured path
3. The checkpoint file exists at the configured path
4. `LocalForgeSLM` builds successfully from `config/model_config.json`
5. Checkpoint weights load into the model without missing or unexpected keys
6. The prompt encodes into a non-empty token ID list
7. The context tensor is cropped to `block_size` if the prompt is too long
8. One forward pass returns logits of shape `[1, T, vocab_size]`
9. The last-token logits have shape `[1, vocab_size]`
10. Logits contain no NaN or Inf values

### Expected output

The check prints three Rich tables:

| Table | Contents |
|---|---|
| Inference Setup | device, checkpoint path, format, tokenizer path, block size, vocab size, params |
| Prompt Readiness | prompt token count, context tokens after crop, input shape |
| Forward Logits Check | logits shape, last-token logits shape, NaN/Inf status, passed |

Then prints:
```
Local inference setup check passed. Model weights, tokenizer, prompt encoding, and logits forward pass are ready.
```

### Configuring inference

All inference settings live in `config/sample_config.json`:

| Field | Default | Description |
|---|---|---|
| `checkpoint_path` | `checkpoints/latest.pt` | Path to `.pt` or `.safetensors` checkpoint |
| `tokenizer_path` | `data/processed/tokenizer.json` | Path to trained tokenizer |
| `prompt` | `"Once upon a time,"` | Prompt to encode |
| `device_preference` | `"auto"` | `"auto"`, `"cuda"`, `"mps"`, or `"cpu"` |
| `context_window_crop` | `true` | Crop prompt if longer than `block_size` |
| `use_amp_for_inference` | `false` | Enable AMP on CUDA (optional) |

### Checkpoint formats

| File | Contents | Use for inference |
|---|---|---|
| `checkpoints/latest.pt` | Model + optimizer + metadata | ✅ Full weight load |
| `checkpoints/best.pt` | Model + optimizer + metadata | ✅ Full weight load |
| `checkpoints/latest.safetensors` | Model weights only | ✅ Weight load (model-only) |
| `checkpoints/best.safetensors` | Model weights only | ✅ Weight load (model-only) |

To use the best checkpoint for inference, update `config/sample_config.json`:
```json
"checkpoint_path": "checkpoints/best.pt"
```

---

## What Is NOT Available Yet

- Temperature, top-k, top-p, repetition penalty — Step 19
- Streaming output — Step 19
- Interactive prompt loop — Step 19

Do not expect generated text in Step 17.

---

## Phase 5, Step 18 — Basic Greedy Generation

### Commands

```bash
# Generate text (greedy argmax, one shot)
python main.py --generate
python main.py --mode sample
python -m src.inference
python -m src.inference --generate

# Setup check only (no generation)
python main.py --check-inference
python -m src.inference --check
```

### How generation works

1. Load tokenizer, model, and checkpoint (same as Step 17 setup)
2. Encode the prompt from `config/sample_config.json` into token IDs
3. For each generation step (up to `max_new_tokens`):
   - Build a context tensor from all tokens so far
   - Crop to `block_size` if needed (left-trim)
   - Run a forward pass under `torch.no_grad()`
   - Extract the last-token logits: shape `[1, vocab_size]`
   - Pick the token with the highest logit (greedy argmax)
   - Append the new token
   - Check EOS stop condition
4. Decode the generated token IDs to text
5. Print the full text (prompt + generation)

### Configuring generation

Key fields in `config/sample_config.json`:

| Field | Default | Description |
|---|---|---|
| `prompt` | `"Once upon a time,"` | Text to continue |
| `max_new_tokens` | `120` | Maximum tokens to generate |
| `stop_on_eos` | `true` | Stop if EOS token is generated |
| `eos_token` | `"<eos>"` | EOS token string |
| `context_window_crop` | `true` | Crop context if prompt exceeds `block_size` |

### Quality expectations

If the generated text looks random, repetitive, or broken, the most likely reasons are:

- **Too few training iterations** — try `python main.py --mode train` with more `max_iters`
- **Tiny training data** — add more `.txt` files to `data/input/`
- **Very small model** — increase `n_embd`, `n_layer` in `model_config.json`
- **Early experimental checkpoint** — the model hasn't converged yet

Greedy generation always picks the single highest-probability token. This tends to produce repetitive text. Temperature, top-k, and top-p sampling (coming in Step 19) add diversity.

### What is NOT available yet

- Temperature sampling — Step 19
- Top-k / top-p sampling — Step 19
- Repetition penalty — Step 19
- Streaming / typewriter output — Step 19
- Interactive prompt loop — Step 19

---

## Important Expectation Note

Small models trained on small datasets will not produce coherent or accurate text. Quality depends entirely on data quality, training steps, and model size.

ForgeMind Studio is an educational toolkit, not a production LLM system.


---

## Phase 5, Step 19 — Sampling Controls

### Commands

```bash
# Sampled generation (uses temperature/top-k/top-p)
python main.py --generate
python main.py --mode sample
python -m src.inference
python -m src.inference --generate

# Original greedy generation (Step 18 behaviour)
python -m src.inference --greedy

# Setup check only
python main.py --check-inference
python -m src.inference --check
```

### Sampling pipeline

For each generation step, the raw logits are processed in this order:

1. **Repetition penalty** — penalise tokens already generated
2. **Temperature** — scale logits (lower = more focused, higher = more random)
3. **Top-k filter** — keep only the K highest-logit candidates
4. **Top-p filter** — keep the smallest group with cumulative probability ≥ p
5. **Softmax** — convert filtered logits to probabilities
6. **Multinomial sample** — sample from the probability distribution

### Sampling settings

Configure in `config/sample_config.json`:

| Field | Default | Description |
|---|---|---|
| `temperature` | `0.8` | Must be > 0. Lower = more focused. |
| `top_k` | `50` | Keep top-K candidates. `null` = disabled. |
| `top_p` | `0.9` | Nucleus threshold. 1.0 = disabled. |
| `repetition_penalty` | `1.0` | > 1.0 reduces repetition. 1.0 = off. |
| `max_new_tokens` | `120` | Maximum tokens to generate. |
| `random_seed` | `1337` | Seed for `torch.manual_seed`. |

### Recommended presets

**Balanced (default):**
```json
"temperature": 0.8,
"top_k": 50,
"top_p": 0.9,
"repetition_penalty": 1.0
```

**Focused:**
```json
"temperature": 0.6,
"top_k": 20,
"top_p": 0.8,
"repetition_penalty": 1.05
```

**Creative:**
```json
"temperature": 1.0,
"top_k": 100,
"top_p": 0.95,
"repetition_penalty": 1.1
```

### Quality note

If the model was trained for only a few smoke-test iterations, sampling controls cannot create strong text quality. Good generation requires enough training data, enough training steps, and a reasonable model size.

### What is NOT available yet

- Streaming / typewriter output — Step 20
- Interactive prompt loop — Step 20
- Chat mode — Step 20


---

## Phase 5, Step 20 — Streaming and Interactive Mode

### Commands

```bash
# One-shot generation with streaming
python main.py --generate
python -m src.inference --generate

# Interactive prompt mode
python main.py --interactive
python -m src.inference --interactive

# Config-driven mode (respects interactive_mode in sample_config.json)
python main.py --mode sample
python -m src.inference
python -m src.inference --sample-mode
```

### Streaming output

Set in `config/sample_config.json`:
```json
"stream_output": true,
"typewriter_delay_seconds": 0.0
```

When `stream_output` is `true`, each generated token is printed immediately as it is produced. Set `typewriter_delay_seconds` > 0 for a typewriter-like effect (e.g. `0.05`).

### Interactive mode

Start a local prompt loop:
```bash
python main.py --interactive
```

At the prompt:
```
ForgeMind prompt> 
```

Type any text and press Enter to generate. Available commands:

| Command | Action |
|---|---|
| `/help` | Show available commands |
| `/clear` | Add visual spacing |
| `/exit` | Exit interactive mode |
| `/quit` | Exit interactive mode |
| Ctrl+C | Exit cleanly |

### Config-driven mode

`python main.py --mode sample` respects `interactive_mode` in `config/sample_config.json`:

- `"interactive_mode": true` → starts interactive loop
- `"interactive_mode": false` → runs one-shot generation

### Important: No chat memory

Each interactive prompt is standalone. The model does not remember previous prompts or its own previous answers. There is no conversation history, no multi-turn context injection, and no persona.

### What is NOT available yet

- Chat memory / conversation history — future feature
- Multi-turn context injection — future feature
- Persona / system prompts — future feature
- Prompt templates — future feature


---

## Checking Inference Readiness with the Dashboard

Run the dashboard to get a read-only view of inference artifacts:

```bash
python main.py --dashboard
```

The dashboard shows whether the tokenizer, sample config, and checkpoint files exist. It does not load the model or generate text. For full inference validation, still use:

```bash
python main.py --check-inference
```


---

## Deep Health Checks Before Inference

Run deep health checks to verify checkpoint path, tokenizer, sample config, and inference readiness:

```bash
python main.py --health-check
```

For real inference setup validation, still use:
```bash
python main.py --check-inference
```


---

## Repair Suggestions Before Inference

If inference setup or generation fails, get safe repair guidance:

```bash
python main.py --repair-plan
```

It may recommend checking sample config, training to create a checkpoint, or regenerating tokenizer/shards. It will not generate text automatically.


---

## Export Inference Readiness Report

Export a Markdown report showing sample config, tokenizer path, checkpoint path, and inference readiness:

```bash
python main.py --export-diagnostics --export-format markdown
```

It does not generate text or start interactive mode.


---

## Testing Before Inference

```bash
python main.py --run-tests --smoke-tests
python main.py --check-inference
```

Tests verify helper safety. Inference check verifies actual checkpoint/tokenizer loading.


---

## Inference Command Safety

- `--check-inference` does not generate text — setup check only
- `--generate` performs one-shot generation
- `--interactive` requires a real terminal (blocked in non-interactive contexts)

```bash
python main.py --check-inference
python main.py --generate
python main.py --interactive
```

If tokenizer or checkpoint is missing, the CLI shows a recovery hint.


---

## Inference Artifacts and Release Prep

Inference depends on tokenizer and checkpoint files. Public release may need to exclude private checkpoints.

```bash
python main.py --release-prep
```

This shows which artifact folders exist and warns if they may need review before distribution.
