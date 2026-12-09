"""Quantization detection tests — Step 34."""
import pytest
from sovereign_backend.model_profiles.quantization import (
    normalize_quantization, detect_from_filename, detect_from_metadata,
    KNOWN_QUANTIZATIONS, QuantizationResult,
)


def test_normalize_known():
    assert normalize_quantization("Q4_K_M") == "Q4_K_M"
    assert normalize_quantization("q4_k_m") == "Q4_K_M"
    assert normalize_quantization("Q8_0") == "Q8_0"
    assert normalize_quantization("F16") == "F16"
    assert normalize_quantization("BF16") == "BF16"


def test_normalize_unknown():
    assert normalize_quantization("XYZQ99") == "unknown"
    assert normalize_quantization("") == "unknown"
    assert normalize_quantization("  ") == "unknown"


def test_detect_from_filename_q4():
    result = detect_from_filename("model-Q4_K_M.gguf")
    assert result.quantization == "Q4_K_M"
    assert result.confidence == "inferred"


def test_detect_from_filename_q8():
    result = detect_from_filename("llama-3-8B-Q8_0.gguf")
    assert result.quantization == "Q8_0"


def test_detect_from_filename_unknown():
    result = detect_from_filename("model.gguf")
    assert result.quantization == "unknown"
    assert result.confidence == "unknown"


def test_detect_from_metadata_verified():
    meta = {"quantization_hint": "Q4_K_M"}
    result = detect_from_metadata(meta, "model.gguf")
    assert result.quantization == "Q4_K_M"
    assert result.confidence == "verified"


def test_detect_from_metadata_no_change_on_filename():
    """Verified quantization must not be overridden by filename."""
    meta = {"quantization_hint": "Q8_0"}
    result = detect_from_metadata(meta, "model-Q4_K_M.gguf")
    assert result.quantization == "Q8_0"
    assert result.confidence == "verified"


def test_detect_from_metadata_falls_back_to_filename():
    meta = {}
    result = detect_from_metadata(meta, "model-Q4_K_S.gguf")
    assert result.quantization == "Q4_K_S"
    assert result.confidence == "inferred"


def test_detect_from_none_metadata_no_filename():
    result = detect_from_metadata(None, None)
    assert result.quantization == "unknown"


def test_known_quantizations_contains_required():
    required = {"F32", "F16", "BF16", "Q8_0", "Q6_K", "Q4_K_M", "Q4_K_S", "Q4_0", "Q2_K"}
    assert required.issubset(set(KNOWN_QUANTIZATIONS))


def test_quantization_confidence_levels():
    # verified from metadata
    r = detect_from_metadata({"quantization_hint": "Q5_K_M"})
    assert r.confidence == "verified"
    # inferred from filename
    r2 = detect_from_filename("model-Q5_K_M.gguf")
    assert r2.confidence == "inferred"
    # unknown
    r3 = detect_from_filename("random.gguf")
    assert r3.confidence == "unknown"
