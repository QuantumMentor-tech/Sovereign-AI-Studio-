"""
Quantization metadata normalization — Step 34.
Detects and normalizes quantization labels from multiple sources.
Never executes quantization tools. Never modifies model files.
"""
from __future__ import annotations
import re
from typing import Optional

__all__ = [
    "KNOWN_QUANTIZATIONS", "normalize_quantization", "detect_from_filename",
    "detect_from_metadata", "QuantizationResult",
]

# Canonical quantization names (ordered by quality, highest first)
KNOWN_QUANTIZATIONS = (
    "F32", "F16", "BF16",
    "Q8_0",
    "Q6_K",
    "Q5_K_M", "Q5_K_S",
    "Q4_K_M", "Q4_K_S", "Q4_0",
    "Q3_K_M",
    "Q2_K",
    "IQ4_XS", "IQ3_M", "IQ2_XXS",
)

# Filename pattern detection (inferred confidence)
_FILENAME_PATTERNS = [
    (re.compile(r'[-_\.]([Ff]32)[-_\.]', re.IGNORECASE), "F32"),
    (re.compile(r'[-_\.]([Ff]16)[-_\.]', re.IGNORECASE), "F16"),
    (re.compile(r'[-_\.]([Bb][Ff]16)[-_\.]', re.IGNORECASE), "BF16"),
    (re.compile(r'q8[_\-]?0', re.IGNORECASE), "Q8_0"),
    (re.compile(r'q6[_\-]?k', re.IGNORECASE), "Q6_K"),
    (re.compile(r'q5[_\-]?k[_\-]?m', re.IGNORECASE), "Q5_K_M"),
    (re.compile(r'q5[_\-]?k[_\-]?s', re.IGNORECASE), "Q5_K_S"),
    (re.compile(r'q4[_\-]?k[_\-]?m', re.IGNORECASE), "Q4_K_M"),
    (re.compile(r'q4[_\-]?k[_\-]?s', re.IGNORECASE), "Q4_K_S"),
    (re.compile(r'q4[_\-]?0', re.IGNORECASE), "Q4_0"),
    (re.compile(r'q3[_\-]?k[_\-]?m', re.IGNORECASE), "Q3_K_M"),
    (re.compile(r'q2[_\-]?k', re.IGNORECASE), "Q2_K"),
    (re.compile(r'iq4[_\-]?xs', re.IGNORECASE), "IQ4_XS"),
    (re.compile(r'iq3[_\-]?m', re.IGNORECASE), "IQ3_M"),
    (re.compile(r'iq2[_\-]?xxs', re.IGNORECASE), "IQ2_XXS"),
]


class QuantizationResult:
    def __init__(
        self,
        quantization: str,
        original_label: Optional[str],
        confidence: str,
    ) -> None:
        self.quantization = quantization
        self.original_label = original_label
        self.confidence = confidence  # "verified", "reported", "inferred", "unknown"


def normalize_quantization(label: str) -> str:
    """Normalize a quantization label to canonical form."""
    if not label:
        return "unknown"
    upper = label.strip().upper()
    # Direct match
    for known in KNOWN_QUANTIZATIONS:
        if upper == known.upper():
            return known
    # Partial match for common patterns
    for pattern, canonical in _FILENAME_PATTERNS:
        if pattern.search(label):
            return canonical
    return "unknown"


def detect_from_filename(filename: str) -> QuantizationResult:
    """Infer quantization from filename. Confidence is 'inferred'."""
    for pattern, canonical in _FILENAME_PATTERNS:
        if pattern.search(filename):
            return QuantizationResult(
                quantization=canonical,
                original_label=filename,
                confidence="inferred",
            )
    return QuantizationResult(quantization="unknown", original_label=filename, confidence="unknown")


def detect_from_metadata(
    metadata: Optional[dict],
    filename: Optional[str] = None,
) -> QuantizationResult:
    """
    Detect quantization with precedence:
    1. Verified GGUF metadata
    2. Reported package metadata
    3. Inferred from filename
    4. Unknown

    Never changes verified metadata based on filename.
    """
    if not metadata:
        if filename:
            return detect_from_filename(filename)
        return QuantizationResult(quantization="unknown", original_label=None, confidence="unknown")

    # Check GGUF quantization_hint from header (verified)
    quant_hint = metadata.get("quantization_hint")
    arch = metadata.get("architecture_hint", "")
    if quant_hint and quant_hint.upper() not in ("UNKNOWN", "NONE", ""):
        normalized = normalize_quantization(quant_hint)
        if normalized != "unknown":
            return QuantizationResult(
                quantization=normalized,
                original_label=quant_hint,
                confidence="verified",
            )

    # Check reported labels from config or manifest
    for key in ("model_format", "quantization", "dtype"):
        val = metadata.get(key)
        if val and str(val).strip():
            normalized = normalize_quantization(str(val))
            if normalized != "unknown":
                return QuantizationResult(
                    quantization=normalized,
                    original_label=str(val),
                    confidence="reported",
                )

    # Fall back to filename
    if filename:
        return detect_from_filename(filename)

    return QuantizationResult(quantization="unknown", original_label=None, confidence="unknown")
