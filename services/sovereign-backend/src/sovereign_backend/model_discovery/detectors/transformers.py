"""
Transformers-compatible model package detector — Step 32.
Reads only allowlisted JSON files. Never imports Python. trust_remote_code=False always.
No network access.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Optional

__all__ = [
    "detect_transformers_package", "inspect_transformers_package",
    "TransformersResult",
]

# Files we may safely read (JSON only, no Python source)
_ALLOWLISTED_FILES = frozenset({
    "config.json",
    "generation_config.json",
    "tokenizer_config.json",
    "tokenizer.json",
    "special_tokens_map.json",
    "model.safetensors.index.json",
    "pytorch_model.bin.index.json",
})

_REQUIRED_FOR_DETECTION = frozenset({"config.json"})
_MAX_JSON_BYTES = 4 * 1024 * 1024  # 4 MiB


class TransformersResult:
    def __init__(
        self,
        valid: bool,
        architecture_hint: Optional[str] = None,
        model_type: Optional[str] = None,
        model_name: Optional[str] = None,
        context_length: Optional[int] = None,
        tokenizer_type: Optional[str] = None,
        has_safetensors: bool = False,
        has_pytorch_bin: bool = False,
        is_sharded: bool = False,
        shard_count: Optional[int] = None,
        runtime_hints: Optional[list[str]] = None,
        metadata_confidence: str = "unknown",
        warnings: Optional[list[str]] = None,
    ) -> None:
        self.valid = valid
        self.architecture_hint = architecture_hint
        self.model_type = model_type
        self.model_name = model_name
        self.context_length = context_length
        self.tokenizer_type = tokenizer_type
        self.has_safetensors = has_safetensors
        self.has_pytorch_bin = has_pytorch_bin
        self.is_sharded = is_sharded
        self.shard_count = shard_count
        self.runtime_hints = runtime_hints or []
        self.metadata_confidence = metadata_confidence
        self.warnings = warnings or []


def detect_transformers_package(directory: Path) -> bool:
    """Return True if directory looks like a Transformers model package."""
    config = directory / "config.json"
    return config.exists() and config.is_file()


def _safe_read_json(path: Path, max_bytes: int) -> Optional[dict]:
    """Read and parse a JSON file with size limit. Returns None on any failure."""
    try:
        size = path.stat().st_size
        if size > max_bytes:
            return None
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            obj = json.load(f)
        if not isinstance(obj, dict):
            return None
        return obj
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None


def inspect_transformers_package(
    directory: Path,
    max_json_bytes: int = _MAX_JSON_BYTES,
) -> TransformersResult:
    """
    Inspect a Transformers model directory.
    Reads only allowlisted JSON files. No Python imports. No network.
    trust_remote_code is always False.
    """
    warnings: list[str] = []

    # Read config.json (required)
    config_path = directory / "config.json"
    config = _safe_read_json(config_path, max_json_bytes)
    if config is None:
        return TransformersResult(valid=False, warnings=["config.json missing or unreadable"])

    # Extract safe fields from config
    model_type = config.get("model_type")
    if model_type:
        model_type = str(model_type)[:64]

    architecture_hint = model_type
    if "architectures" in config:
        archs = config.get("architectures")
        if isinstance(archs, list) and archs:
            architecture_hint = str(archs[0])[:64]

    # Context length — various field names
    context_length: Optional[int] = None
    for ctx_key in ("max_position_embeddings", "n_ctx", "seq_length",
                    "max_seq_len", "context_length"):
        v = config.get(ctx_key)
        if isinstance(v, int) and 0 < v <= 10_000_000:
            context_length = v
            break

    model_name = config.get("name_or_path") or config.get("_name_or_path")
    if model_name:
        # Sanitize — may be a HuggingFace repo ID (metadata only, no network call)
        model_name = str(model_name)[:128]

    # Tokenizer
    tokenizer_type: Optional[str] = None
    tok_config_path = directory / "tokenizer_config.json"
    if tok_config_path.exists():
        tok_config = _safe_read_json(tok_config_path, max_json_bytes)
        if tok_config:
            tt = tok_config.get("tokenizer_class") or tok_config.get("model_type")
            if tt:
                tokenizer_type = str(tt)[:64]

    # Detect weight files
    has_safetensors = any(directory.glob("*.safetensors"))
    has_pytorch_bin = any(directory.glob("*.bin"))
    is_sharded = (directory / "model.safetensors.index.json").exists() or \
                 (directory / "pytorch_model.bin.index.json").exists()

    shard_count: Optional[int] = None
    if is_sharded:
        idx_st = directory / "model.safetensors.index.json"
        idx_pt = directory / "pytorch_model.bin.index.json"
        for idx_path in (idx_st, idx_pt):
            if idx_path.exists():
                idx = _safe_read_json(idx_path, max_json_bytes)
                if idx and isinstance(idx.get("weight_map"), dict):
                    shard_count = len(set(idx["weight_map"].values()))
                    break

    # Runtime hints
    runtime_hints: list[str] = []
    if has_safetensors:
        runtime_hints.append("transformers")
    if has_pytorch_bin:
        runtime_hints.append("pytorch")

    confidence = "reported" if config else "unknown"

    return TransformersResult(
        valid=True,
        architecture_hint=architecture_hint,
        model_type=model_type,
        model_name=model_name,
        context_length=context_length,
        tokenizer_type=tokenizer_type,
        has_safetensors=has_safetensors,
        has_pytorch_bin=has_pytorch_bin,
        is_sharded=is_sharded,
        shard_count=shard_count,
        runtime_hints=runtime_hints,
        metadata_confidence=confidence,
        warnings=warnings,
    )
