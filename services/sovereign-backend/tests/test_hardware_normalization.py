"""Hardware normalization tests — Step 31."""
import pytest
from sovereign_backend.hardware.normalization import (
    normalize_architecture, normalize_cpu_vendor, normalize_instruction_hints,
    classify_resource_tier, synthesize_device_id, safe_int, safe_float,
    scrub_string,
)


def test_normalize_architecture():
    assert normalize_architecture("AMD64") == "x86_64"
    assert normalize_architecture("x86_64") == "x86_64"
    assert normalize_architecture("x64") == "x86_64"
    assert normalize_architecture("aarch64") == "arm64"
    assert normalize_architecture("ARM64") == "arm64"
    assert normalize_architecture(None) == "unknown"
    assert normalize_architecture("") == "unknown"


def test_normalize_cpu_vendor():
    assert normalize_cpu_vendor("GenuineIntel") == "Intel"
    assert normalize_cpu_vendor("AuthenticAMD") == "AMD"
    assert normalize_cpu_vendor("Apple M1") == "Apple"
    assert normalize_cpu_vendor(None) is None
    assert normalize_cpu_vendor("") is None


def test_normalize_instruction_hints():
    flags = ["avx2", "avx", "sse4_2", "fpu", "cx8"]
    hints = normalize_instruction_hints(flags)
    assert "avx2" in hints
    assert "avx" in hints
    assert "sse4_2" in hints
    assert "fpu" not in hints  # Not in approved set


def test_normalize_instruction_hints_neon():
    hints = normalize_instruction_hints(["neon", "fp", "advanced"])
    assert "neon" in hints


def test_normalize_instruction_hints_avx512():
    hints = normalize_instruction_hints(["avx512f", "avx512bw"])
    assert "avx512" in hints


def test_synthesize_device_id():
    assert synthesize_device_id("gpu", 0) == "gpu-0"
    assert synthesize_device_id("gpu", 1) == "gpu-1"
    assert synthesize_device_id("accelerator", 2) == "accelerator-2"
    # Special chars stripped
    assert "serial" not in synthesize_device_id("gpu", 0)


def test_safe_int():
    assert safe_int("42") == 42
    assert safe_int("0") == 0
    assert safe_int("abc") is None
    assert safe_int(None) is None
    assert safe_int(-1) is None  # Negative rejected


def test_safe_float():
    assert safe_float("3.14") == pytest.approx(3.14)
    assert safe_float(None) is None
    assert safe_float("bad") is None


def test_scrub_string_removes_control_chars():
    from sovereign_backend.hardware.privacy import scrub_string
    result = scrub_string("Intel\x00Core")
    assert "\x00" not in (result or "")


def test_scrub_string_truncates():
    from sovereign_backend.hardware.privacy import scrub_string
    long_str = "A" * 200
    result = scrub_string(long_str)
    assert result is not None
    assert len(result) <= 160


def test_scrub_string_none():
    from sovereign_backend.hardware.privacy import scrub_string
    assert scrub_string(None) is None
    assert scrub_string("") is None
