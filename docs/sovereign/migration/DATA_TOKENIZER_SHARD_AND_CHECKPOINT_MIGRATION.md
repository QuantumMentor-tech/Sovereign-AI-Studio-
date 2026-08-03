# Data, Tokenizer, Shard, and Checkpoint Migration

> **Status:** Confirmed for Phase 1 Step 6

---

## 1. Core Rule: Artifact Immutability

**Existing datasets, tokenizer files, shard files, and checkpoints are never overwritten
during migration.** This is a non-negotiable rule. Any operation that could overwrite
an existing artifact blocks migration.

---

## 2. Dataset Migration

### Current State (from Phase 1 Step 1 audit)

| Artifact | Present | Format | Private Risk |
|---|---|---|---|
| `data/input/sample.txt` | Yes | UTF-8 text | Low |
| `data/processed/corpus_clean.txt` | Yes | UTF-8 text | High |
| `data/processed/cleaning_report.json` | Yes | JSON | Moderate |
| `data/processed/tokenizer.json` | No | — | — |
| `data/shards/train.bin` / `val.bin` | No | — | — |
| `data/shards/meta.json` | No | — | — |

### Rules

- Never migrate data automatically on startup
- Never upload datasets to external services
- Never copy private datasets without explicit user approval
- Preserve original encoding (UTF-8 throughout)
- Record file hashes (SHA-256) before and after any operation that touches data files
- Classify sensitivity before any operation
- Preserve original path references through adapters where possible

### Registration-First Strategy

Early migration registers dataset paths in the Sovereign artifact registry **without moving files**:

```
ArtifactRecord {
  id: "dataset-001",
  type: "text_corpus",
  path: "data/processed/corpus_clean.txt",  // original path preserved
  hash: "sha256:...",
  sensitivity: "high",
  created: "...",
  source: "forgemind_cleaning_pipeline",
  retention_policy: "user_controlled"
}
```

### Dataset Conversion

Conversion (e.g., re-cleaning or re-tokenizing with a new pipeline) requires:
1. Source hash recorded before conversion
2. New artifact created at a new path with new version identifier
3. Conversion report generated
4. Original file preserved
5. Token/character counts compared
6. User approval before new artifact becomes canonical

---

## 3. Tokenizer Compatibility

### Format

HuggingFace BPE JSON format. Loaded via `tokenizers.Tokenizer.from_file()`.
Saved via `tokenizer.save(str(path))`.

### Protected Properties (must not change silently)

| Property | Value | Rule |
|---|---|---|
| Vocabulary format | HuggingFace BPE JSON | Exact format preserved |
| Special token strings | `<pad>`, `<unk>`, `<bos>`, `<eos>` | Must not change |
| Special token IDs | pad=0, unk=1, bos=2, eos=3 | Must not change silently |
| Vocabulary ordering | BPE merge order | Must not change |
| Merge rules | All merges | Must not change |
| Pre-tokenizer | `ByteLevel(add_prefix_space=False)` | Must not change silently |
| Decoder | `ByteLevelDecoder` | Must not change silently |
| Unknown-token behavior | Maps to `<unk>` | Must not change |
| EOS behavior | Stops generation when `stop_on_eos=True` | Must not change |

### Tokenizer Rules

- Token IDs must not change silently
- Tokenizer versions must be recorded in the artifact registry
- A tokenizer mismatch must block model loading (not silently proceed)
- Converted tokenizers require round-trip tests (encode → decode produces equivalent text)
- Original tokenizer files are never overwritten

### Tokenizer Version Record

```json
{
  "tokenizer_format_version": "1",
  "algorithm": "bpe",
  "library": "tokenizers",
  "vocab_size": 16000,
  "special_tokens": {"<pad>": 0, "<unk>": 1, "<bos>": 2, "<eos>": 3},
  "source_file_hash": "sha256:...",
  "created_at": "..."
}
```

---

## 4. Shard Compatibility

### Format

Raw flat binary array of token IDs. No headers. No metadata inside the file.
dtype: `uint16` (for vocab_size 16000). Big/little endian: platform default (documented in `meta.json`).

### Metadata (`meta.json`) Required Fields

`format`, `train_bin_path`, `val_bin_path`, `tokenizer_path`, `vocab_size`, `dtype`,
`total_tokens`, `train_tokens`, `val_tokens`, `train_ratio`, `block_size`, `special_token_ids`

### Shard Rules

- Existing shards remain immutable
- New loaders may read existing shards through an adapter
- Re-sharding must create a new version at a new path
- Re-sharding must not overwrite source shards
- Token counts must be compared (new shard total == old shard total)
- Validation samples must match after re-encoding
- Sequence-boundary behavior must be tested
- Shard metadata must be registered in the artifact registry

### Shard Validation Requirements

Before any shard is used in training through the Sovereign backend:
1. File size matches expected (tokens × bytes-per-token)
2. Token count matches `meta.json`
3. dtype matches `meta.json`
4. At least one random batch loads without error
5. Token IDs are within vocabulary bounds

---

## 5. Model Configuration Compatibility

### Protected Fields

All `LocalForgeConfig` fields must remain loadable from legacy JSON:

`vocab_size`, `block_size`, `n_layer`, `n_head`, `n_embd`, `dropout`, `bias`, `tie_weights`,
`attention_backend`, `use_scaled_dot_product_attention`, `use_manual_attention_fallback`,
`layer_norm_eps`, `initializer_range`, `mlp_ratio`, `activation`, `max_parameter_count`,
`min_parameter_count`, `enforce_parameter_range`, `shape_assertions_enabled`, `random_seed`

### Rules

- Existing config files remain readable without modification
- Missing future fields receive explicit defaults (documented)
- Unknown fields are preserved or reported — never silently discarded
- Architecture-changing fields (e.g., `n_embd`, `n_layer`, `n_head`) require a new model compatibility version
- Model loading must validate configuration against the checkpoint state
- Model configuration must be stored with checkpoints (it already is — `checkpoint["model_config"]`)

---

## 6. Checkpoint Compatibility

### Format

PyTorch `.pt` files via `torch.save()` / `torch.load()`.
Optional safetensors export (model weights only).

### Required Payload Keys (checkpoint_version=1)

`project_name`, `engine_name`, `checkpoint_version`, `created_at`, `iteration`,
`next_iteration`, `train_loss`, `val_loss`, `best_val_loss`, `tokens_seen`,
`model_state_dict`, `optimizer_state_dict`, `scaler_state_dict`, `train_config`,
`model_config`, `extra`

### Checkpoint Rules

- Existing checkpoints remain immutable
- Do not overwrite legacy checkpoints
- Do not load untrusted checkpoints automatically
- `torch.load()` must use `weights_only=True` in all adapter code (addresses SEC-01/SEC-02)
- Converted checkpoints create a new artifact with a new name
- Conversion preserves source hash and reports equivalence
- Incompatible checkpoints are quarantined, not deleted
- `next_iteration == iteration + 1` enforced by `validate_checkpoint_payload()`

### Checkpoint Compatibility Levels

| Level | Description | When Used |
|---|---|---|
| Exact load | Load `.pt` with same model config | Normal operation |
| Load through adapter | Adapter wraps `load_training_checkpoint()` | Sovereign backend jobs |
| Convert with validation | Create new format; validate model output shape equivalence | Future format migrations |
| Read metadata only | Read payload fields without loading weights | Registry inspection |
| Unsupported | Format changed; cannot load | Block with clear error |
| Quarantined | Potential integrity issue; not loaded automatically | Security or validation failure |

### Security: Checkpoint Loading

All checkpoint loading through the Sovereign adapter must use `weights_only=True`:

```python
# Required pattern in adapter code (NOT yet implemented in Step 6)
payload = torch.load(path, map_location=map_location, weights_only=True)
```

This addresses ARCH-RISK-011 documented in the architecture risk register.

---

## 7. Artifact Hash Registry

Every artifact involved in migration must have a recorded SHA-256 hash before and after
any operation. The hash record must include:
- Pre-operation hash
- Post-operation hash (if modified)
- Operation description
- Timestamp
- Operator (user or automated process)
- Approval reference (if applicable)
