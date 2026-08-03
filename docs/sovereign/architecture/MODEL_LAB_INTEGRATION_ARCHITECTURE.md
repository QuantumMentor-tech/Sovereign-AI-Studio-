# Model Lab Integration Architecture

> **Status:** Blueprint — Phase 1 Step 5
> ForgeMind Studio and NanoText-Core are preserved exactly.
> This document defines how they will be integrated, not modified.

---

## 1. Preservation Commitment

ForgeMind Studio and NanoText-Core must remain functional throughout all Sovereign AI Studio
development phases. The integration strategy is adapter-first — wrap rather than rewrite.

**What is preserved exactly (from `FORGEMIND_COMPATIBILITY_CONTRACT.md`):**
- All CLI commands (`--mode train`, `--generate`, `--check-*`, etc.)
- All four JSON config schemas
- Tokenizer format (HuggingFace BPE JSON)
- Shard format (raw binary + `meta.json`)
- Checkpoint schema (`checkpoint_version=1`, all payload keys)
- Model forward signature (`forward(idx, targets) → (logits, loss)`)
- Test expectations (123 tests, 103 passing, pre-existing failures documented)

---

## 2. Integration Strategy

```mermaid
graph TB
    subgraph "Sovereign AI Studio"
        D["Sovereign Desktop\n(Electron + React)"]
        B["Sovereign Backend\n(Python)"]
        MLA["Model Lab API\n(planned)"]
        FCA["ForgeMind Compatibility Adapter\n(planned — Phase 14)"]
    end

    subgraph "Legacy (Preserved)"
        FM["ForgeMind Studio\n(Python CLI)"]
        NTC["NanoText-Core\n(PyTorch model engine)"]
        CFG["JSON Configs\n(data/model/train/sample)"]
        TOK["Tokenizer\n(HuggingFace BPE)"]
        SHD["Shards\n(train.bin, val.bin)"]
        CPT["Checkpoints\n(.pt, .safetensors)"]
    end

    D <--> MLA
    B --> MLA
    MLA --> FCA
    FCA --> FM
    FCA --> NTC
    FM --> CFG
    FM --> TOK
    FM --> SHD
    FM --> CPT

    style FCA fill:#ffe0b2
    style MLA fill:#ffe0b2
```

**Note:** Orange boxes (FCA, MLA) are planned for Phase 14. The legacy components are
preserved as-is until the adapter is implemented.

---

## 3. ForgeMind Compatibility Adapter

The adapter wraps ForgeMind modules behind a stable API without requiring changes to ForgeMind source code.

### Adapter Responsibilities

| Responsibility | Description |
|---|---|
| Dataset operations | Invoke `data_prep.run_text_cleaning_pipeline()`, `tokenizer_train.run_tokenizer_training_pipeline()`, `shard_writer.run_shard_generation_pipeline()` |
| Training job management | Invoke `train.run_training_loop()` with cancellation token |
| Checkpoint operations | Invoke `checkpoint.save_training_checkpoint()`, `load_training_checkpoint()`, `maybe_resume_training()` |
| Inference operations | Invoke `inference.run_sampled_generation()`, `run_inference_setup_check()` |
| Diagnostics | Invoke `diagnostics.run_unified_dashboard()`, `run_deep_health_checks()`, `run_repair_plan()` |
| Config management | Load and validate all four JSON configs |
| Status reporting | Translate ForgeMind status to Sovereign Job status |
| Progress streaming | Convert ForgeMind console output to structured progress events |
| Error translation | Map ForgeMind exceptions to Sovereign error types |

### Adapter Rules

- The adapter must never modify ForgeMind source files
- The adapter must never change ForgeMind CLI behavior
- The adapter must use ForgeMind's Python API directly (import, not subprocess) where feasible
- The adapter may use subprocess for operations requiring the ForgeMind CLI
- The adapter must translate all relative paths correctly for the running environment
- The adapter must handle ForgeMind's known issues (e.g., `run_deep_health_checks` NameError) gracefully

---

## 4. Model Lab Jobs

Model Lab operations are managed as Sovereign jobs with full job lifecycle support.

| Job Type | ForgeMind Operation | Cancellable | Progress Events |
|---|---|---|---|
| `model_lab.prepare_data` | `run_text_cleaning_pipeline` + `run_tokenizer_training_pipeline` + `run_shard_generation_pipeline` | Partial | Per-step |
| `model_lab.train` | `run_training_loop()` | Yes | Per-iteration |
| `model_lab.validate` | `run_validation_loop()` | Yes | Per-batch |
| `model_lab.checkpoint_save` | `save_training_checkpoint()` | No | Completion |
| `model_lab.resume` | `maybe_resume_training()` | Yes | Per-iteration |
| `model_lab.inference` | `run_sampled_generation()` | Yes | Per-token |
| `model_lab.diagnostics` | `run_unified_dashboard()` | No | Completion |
| `model_lab.health_check` | `run_deep_health_checks()` | No | Completion |
| `model_lab.repair_plan` | `run_repair_plan()` | No | Completion |

**Training cancellation rule:** Cancelling a training job must stop the loop cleanly,
save the latest checkpoint (if training was in progress), and record a cancellation event.
It must not corrupt the checkpoint store.

---

## 5. ForgeMind Artifact Registry

All ForgeMind artifacts are tracked in the Sovereign artifact store with sensitivity classification.

| Artifact | Sensitivity | Exclude from Public Dist. |
|---|---|---|
| `data/processed/corpus_clean.txt` | High (user text) | Yes |
| `data/processed/cleaning_report.json` | Moderate | Yes |
| `data/processed/tokenizer.json` | Low–Medium | Conditional |
| `data/shards/train.bin` / `val.bin` | Derived from user data | Yes |
| `data/shards/meta.json` | Low | Optional |
| `checkpoints/latest.pt` / `best.pt` | None (model weights) | User choice |
| `checkpoints/*.safetensors` | None (model weights) | User choice |
| `logs/train_log.jsonl` | None | Yes |

---

## 6. CLI Coexistence

The ForgeMind CLI must remain fully functional alongside the Sovereign desktop application.

| Scenario | Behavior |
|---|---|
| User runs `python main.py --mode train` directly | Executes normally — Sovereign desktop not required |
| Sovereign desktop triggers a training job | Uses ForgeMind Compatibility Adapter (same underlying modules) |
| User runs `python main.py --health-check` | Executes normally (known NameError issue documented) |
| Sovereign desktop shows Model Lab diagnostics | Uses adapter, which calls diagnostics modules |

**Rule:** The Sovereign desktop must not interfere with ForgeMind CLI execution.
Both can run simultaneously if they target different working directories or configs.

---

## 7. Desktop Model Lab Interface (Planned — Phase 14)

The future Model Lab desktop UI will expose:
- Dataset preparation pipeline (file picker → clean → tokenize → shard)
- Tokenizer inspection and training controls
- Training job launcher with hyperparameter display
- Real-time training progress (loss curves, iteration count)
- Checkpoint registry browser
- Inference sandbox (prompt → output)
- Diagnostics dashboard
- Repair suggestions viewer
- Training log viewer

All of these are planned for Phase 14. None exist yet.
