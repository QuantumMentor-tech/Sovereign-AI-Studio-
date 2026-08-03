"""Temporary verification script for Phase 2 Steps 6 + 7. Safe to delete."""
import sys, json, traceback
from pathlib import Path

ROOT = Path(__file__).parent
results = {}

def check(label, fn):
    try:
        fn()
        results[label] = "PASS"
        print(f"[PASS] {label}")
    except Exception as e:
        results[label] = f"FAIL: {e}"
        print(f"[FAIL] {label}: {e}")
        traceback.print_exc()


# ── 1. tokenizer_io imports ────────────────────────────────────────────────
def test_tokenizer_io_imports():
    from src.tokenizer_io import (
        save_tokenizer, load_tokenizer, encode_text,
        get_special_token_ids, tokenizer_vocab_size,
    )
check("src.tokenizer_io imports", test_tokenizer_io_imports)


# ── 2. tokenizer_train imports ─────────────────────────────────────────────
def test_tokenizer_train_imports():
    from src.tokenizer_train import (
        train_bpe_tokenizer, write_tokenizer_report,
        run_tokenizer_training_pipeline, main,
    )
check("src.tokenizer_train imports", test_tokenizer_train_imports)


# ── 3. shard_writer imports ────────────────────────────────────────────────
def test_shard_writer_imports():
    from src.shard_writer import (
        ShardWriteResult, resolve_project_path, validate_shard_config,
        read_clean_corpus, encode_corpus_to_ids, choose_token_dtype,
        split_token_ids, write_bin_file, make_relative_path,
        write_metadata, write_shard_report, validate_written_bin,
        run_shard_generation_pipeline, main,
    )
check("src.shard_writer imports", test_shard_writer_imports)


# ── 4. ShardWriteResult dataclass ──────────────────────────────────────────
def test_shard_result():
    from src.shard_writer import ShardWriteResult
    from dataclasses import asdict
    r = ShardWriteResult(
        train_bin_path="data/shards/train.bin",
        val_bin_path="data/shards/val.bin",
        meta_path="data/shards/meta.json",
        report_path="data/shards/shard_report.json",
        total_tokens=1000, train_tokens=900, val_tokens=100,
        vocab_size=16000, dtype="uint16", train_ratio=0.9,
    )
    d = asdict(r)
    assert d["total_tokens"] == 1000
    assert d["dtype"] == "uint16"
check("ShardWriteResult dataclass", test_shard_result)


# ── 5. choose_token_dtype ──────────────────────────────────────────────────
def test_dtype():
    from src.shard_writer import choose_token_dtype
    import numpy as np
    assert choose_token_dtype(16000) == np.dtype("uint16")
    assert choose_token_dtype(65535) == np.dtype("uint16")
    assert choose_token_dtype(65536) == np.dtype("uint32")
check("choose_token_dtype", test_dtype)


# ── 6. split_token_ids ─────────────────────────────────────────────────────
def test_split():
    from src.shard_writer import split_token_ids
    ids = list(range(10000))
    train, val = split_token_ids(ids, 0.9, 256)
    assert len(train) + len(val) == 10000
    assert len(train) >= 257
    assert len(val) >= 257
    assert len(train) > len(val)
check("split_token_ids", test_split)


# ── 7. validate_shard_config ───────────────────────────────────────────────
def test_validate_config():
    from src.shard_writer import validate_shard_config
    from src.errors import DataPipelineError
    data = {
        "clean_corpus_path": "data/processed/corpus_clean.txt",
        "tokenizer_path":    "data/processed/tokenizer.json",
        "train_bin_path":    "data/shards/train.bin",
        "val_bin_path":      "data/shards/val.bin",
        "metadata_path":     "data/shards/meta.json",
        "train_ratio": 0.9,
        "vocab_size":  16000,
    }
    model = {"vocab_size": 16000, "block_size": 256}
    validate_shard_config(data, model)  # should not raise

    # Mismatch should raise
    try:
        validate_shard_config(data, {**model, "vocab_size": 32000})
        assert False, "Should have raised"
    except DataPipelineError:
        pass
check("validate_shard_config", test_validate_config)


# ── 8. Full tokenizer training pipeline ────────────────────────────────────
def test_tokenizer_pipeline():
    from src.tokenizer_train import run_tokenizer_training_pipeline
    summary = run_tokenizer_training_pipeline()
    assert summary["actual_vocab_size"] > 0
    tok_path = ROOT / "data" / "processed" / "tokenizer.json"
    assert tok_path.exists(), "tokenizer.json was not created"
    rep_path = ROOT / "data" / "processed" / "tokenizer_report.json"
    assert rep_path.exists(), "tokenizer_report.json was not created"
    data = json.loads(rep_path.read_text())
    assert data["actual_vocab_size"] > 0
check("run_tokenizer_training_pipeline end-to-end", test_tokenizer_pipeline)


# ── 9. Full shard generation pipeline ─────────────────────────────────────
def test_shard_pipeline():
    import numpy as np
    from src.shard_writer import run_shard_generation_pipeline
    summary = run_shard_generation_pipeline()

    train_bin = ROOT / "data" / "shards" / "train.bin"
    val_bin   = ROOT / "data" / "shards" / "val.bin"
    meta_json = ROOT / "data" / "shards" / "meta.json"
    rep_json  = ROOT / "data" / "shards" / "shard_report.json"

    assert train_bin.exists(), "train.bin not created"
    assert val_bin.exists(),   "val.bin not created"
    assert meta_json.exists(), "meta.json not created"
    assert rep_json.exists(),  "shard_report.json not created"

    # Validate JSON files
    meta = json.loads(meta_json.read_text())
    assert meta["total_tokens"] == summary["total_tokens"]
    assert "format" in meta
    assert "notes" in meta
    assert meta["format"] == "raw_token_id_binary"

    report = json.loads(rep_json.read_text())
    assert report["total_tokens"] > 0
    assert "readiness_note" in report

    # Validate .bin file sizes
    dtype = np.dtype(meta["dtype"])
    expected_train_bytes = meta["train_tokens"] * dtype.itemsize
    expected_val_bytes   = meta["val_tokens"]   * dtype.itemsize
    assert train_bin.stat().st_size == expected_train_bytes, \
        f"train.bin size mismatch: {train_bin.stat().st_size} != {expected_train_bytes}"
    assert val_bin.stat().st_size == expected_val_bytes, \
        f"val.bin size mismatch: {val_bin.stat().st_size} != {expected_val_bytes}"

    # .bin files must not contain string metadata
    train_raw = train_bin.read_bytes()
    assert b"project_name" not in train_raw
    assert b"ForgeMind" not in train_raw

    # corpus_clean.txt must not be modified
    corpus = ROOT / "data" / "processed" / "corpus_clean.txt"
    text = corpus.read_text(encoding="utf-8")
    assert "ForgeMind Studio is an offline toolkit" in text

    # No pickle files
    assert not (ROOT / "data" / "shards" / "meta.pkl").exists()
check("run_shard_generation_pipeline end-to-end", test_shard_pipeline)


# ── 10. main.py routing ────────────────────────────────────────────────────
def test_main_prepare_data():
    import main as m
    sys.argv = ["main.py", "--mode", "prepare-data"]
    rc = m.main()
    assert rc == 0, f"Expected 0, got {rc}"
check("main.py --mode prepare-data returns 0", test_main_prepare_data)


# ── 11. Other modes still Coming Soon ─────────────────────────────────────
def test_coming_soon():
    import main as m
    for mode in ["train", "sample", "diagnostics"]:
        sys.argv = ["main.py", "--mode", mode]
        rc = m.main()
        assert rc == 0, f"Mode {mode} returned {rc}"
check("train/sample/diagnostics still Coming Soon", test_coming_soon)


# ── 12. No pickle / .pkl files ─────────────────────────────────────────────
def test_no_pickle():
    import glob
    pkl_files = glob.glob(str(ROOT / "**" / "*.pkl"), recursive=True)
    assert len(pkl_files) == 0, f"Unexpected .pkl files: {pkl_files}"
check("No .pkl files created", test_no_pickle)


# ── Summary ────────────────────────────────────────────────────────────────
print()
print("=" * 60)
passed = sum(1 for v in results.values() if v == "PASS")
total  = len(results)
print(f"Results: {passed}/{total} checks passed")
failed = [(k, v) for k, v in results.items() if v != "PASS"]
if failed:
    print("Failed:")
    for k, v in failed:
        print(f"  {k}: {v}")
    sys.exit(1)
else:
    print("All checks passed.")
