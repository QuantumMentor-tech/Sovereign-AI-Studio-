"""
GGUF model detector — Step 32.
Reads only magic bytes, version, and bounded header metadata.
Never loads tensor data. Never maps entire file.
"""
from __future__ import annotations
import struct
from pathlib import Path
from typing import Optional

__all__ = ["detect_gguf", "inspect_gguf", "GGUFDetectionResult"]

# GGUF magic: 'GGUF' as 4 bytes
_GGUF_MAGIC = b"GGUF"
_GGUF_EXTENSIONS = frozenset({".gguf"})
_MAX_STRING_READ = 256  # max metadata string length to read
_MAX_METADATA_KEYS = 128


class GGUFDetectionResult:
    def __init__(
        self,
        valid: bool,
        architecture_hint: Optional[str] = None,
        quantization_hint: Optional[str] = None,
        context_length: Optional[int] = None,
        parameter_count: Optional[int] = None,
        tensor_count: Optional[int] = None,
        model_name: Optional[str] = None,
        metadata_confidence: str = "unknown",
        warnings: Optional[list[str]] = None,
    ) -> None:
        self.valid = valid
        self.architecture_hint = architecture_hint
        self.quantization_hint = quantization_hint
        self.context_length = context_length
        self.parameter_count = parameter_count
        self.tensor_count = tensor_count
        self.model_name = model_name
        self.metadata_confidence = metadata_confidence
        self.warnings = warnings or []


def detect_gguf(path: Path) -> bool:
    """Return True if file looks like a valid GGUF (magic check only)."""
    if path.suffix.lower() not in _GGUF_EXTENSIONS:
        return False
    try:
        with open(path, "rb") as f:
            magic = f.read(4)
        return magic == _GGUF_MAGIC
    except OSError:
        return False


def inspect_gguf(path: Path, max_bytes: int) -> GGUFDetectionResult:
    """
    Inspect GGUF header for safe metadata.
    Never reads tensor data. Never allocates tensors.
    """
    warnings: list[str] = []
    try:
        with open(path, "rb") as f:
            # Read magic
            magic = f.read(4)
            if magic != _GGUF_MAGIC:
                return GGUFDetectionResult(valid=False, warnings=["Invalid GGUF magic"])

            # Read version (uint32 LE)
            ver_bytes = f.read(4)
            if len(ver_bytes) < 4:
                return GGUFDetectionResult(valid=False, warnings=["Truncated GGUF header"])
            version = struct.unpack_from("<I", ver_bytes)[0]
            if version not in (1, 2, 3):
                return GGUFDetectionResult(
                    valid=False,
                    warnings=[f"Unsupported GGUF version: {version}"],
                )

            # Read tensor count (uint64 LE)
            tc_bytes = f.read(8)
            if len(tc_bytes) < 8:
                return GGUFDetectionResult(valid=False, warnings=["Truncated tensor count"])
            tensor_count = struct.unpack_from("<Q", tc_bytes)[0]
            if tensor_count > 100_000:
                warnings.append(f"Unusually high tensor count: {tensor_count}")

            # Read metadata key-value count (uint64 LE)
            kv_bytes = f.read(8)
            if len(kv_bytes) < 8:
                return GGUFDetectionResult(valid=False, warnings=["Truncated KV count"])
            kv_count = struct.unpack_from("<Q", kv_bytes)[0]
            if kv_count > 10_000:
                return GGUFDetectionResult(
                    valid=False,
                    warnings=[f"Implausible KV count: {kv_count}"],
                )

            # Read bounded metadata
            metadata = _read_gguf_metadata(f, kv_count, max_bytes, warnings)

        # Extract safe fields from metadata
        arch = metadata.get("general.architecture")
        model_name = metadata.get("general.name")
        ctx_len = metadata.get("llama.context_length") or metadata.get("context_length")
        quant_hint = metadata.get("general.quantization_version")
        if quant_hint is None:
            # Try to infer quantization from filename
            fname = path.name.lower()
            for q in ("q4_k_m", "q4_k_s", "q5_k_m", "q8_0", "q6_k", "q4_0",
                      "q4_1", "q5_0", "q5_1", "q2_k", "q3_k_m", "f16", "f32"):
                if q in fname:
                    quant_hint = q.upper()
                    break

        # Safe string cleanup
        if arch:
            arch = str(arch)[:64]
        if model_name:
            model_name = str(model_name)[:128]
        if ctx_len:
            try:
                ctx_len = int(ctx_len)
                if ctx_len <= 0 or ctx_len > 10_000_000:
                    ctx_len = None
            except (ValueError, TypeError):
                ctx_len = None

        return GGUFDetectionResult(
            valid=True,
            architecture_hint=arch,
            quantization_hint=quant_hint,
            context_length=ctx_len,
            tensor_count=int(tensor_count) if tensor_count < 100_000 else None,
            model_name=model_name,
            metadata_confidence="verified",
            warnings=warnings,
        )

    except OSError as exc:
        return GGUFDetectionResult(valid=False, warnings=[f"IO error: {type(exc).__name__}"])
    except struct.error:
        return GGUFDetectionResult(valid=False, warnings=["Malformed GGUF binary structure"])
    except Exception as exc:
        return GGUFDetectionResult(valid=False, warnings=[f"Parse error: {type(exc).__name__}"])


def _read_gguf_string(f, max_len: int) -> str | None:
    """Read a GGUF string (uint64 length + UTF-8 bytes). Bounded."""
    try:
        len_bytes = f.read(8)
        if len(len_bytes) < 8:
            return None
        str_len = struct.unpack_from("<Q", len_bytes)[0]
        if str_len > max_len:
            f.read(min(str_len, max_len))  # consume but discard
            return None
        raw = f.read(str_len)
        return raw.decode("utf-8", errors="replace") if raw else None
    except Exception:
        return None


def _read_gguf_value(f, vtype: int, max_str: int) -> object:
    """Read a GGUF metadata value based on type. Bounded."""
    # Type codes: 0=uint8, 1=int8, 2=uint16, 3=int16, 4=uint32, 5=int32,
    #             6=float32, 7=bool, 8=string, 9=array, 10=uint64, 11=int64, 12=float64
    try:
        if vtype == 0:
            return struct.unpack_from("<B", f.read(1))[0]
        elif vtype == 1:
            return struct.unpack_from("<b", f.read(1))[0]
        elif vtype == 2:
            return struct.unpack_from("<H", f.read(2))[0]
        elif vtype == 3:
            return struct.unpack_from("<h", f.read(2))[0]
        elif vtype == 4:
            return struct.unpack_from("<I", f.read(4))[0]
        elif vtype == 5:
            return struct.unpack_from("<i", f.read(4))[0]
        elif vtype == 6:
            return struct.unpack_from("<f", f.read(4))[0]
        elif vtype == 7:
            return bool(struct.unpack_from("<B", f.read(1))[0])
        elif vtype == 8:
            return _read_gguf_string(f, max_str)
        elif vtype == 10:
            return struct.unpack_from("<Q", f.read(8))[0]
        elif vtype == 11:
            return struct.unpack_from("<q", f.read(8))[0]
        elif vtype == 12:
            return struct.unpack_from("<d", f.read(8))[0]
        elif vtype == 9:
            # Array: read element type and count, then consume
            et_bytes = f.read(4)
            cnt_bytes = f.read(8)
            if len(et_bytes) < 4 or len(cnt_bytes) < 8:
                return None
            elem_type = struct.unpack_from("<I", et_bytes)[0]
            count = struct.unpack_from("<Q", cnt_bytes)[0]
            if count > 10_000:
                return None  # Skip large arrays
            for _ in range(count):
                _read_gguf_value(f, elem_type, max_str)
            return None
        else:
            return None
    except Exception:
        return None


def _read_gguf_metadata(f, kv_count: int, max_bytes: int, warnings: list[str]) -> dict:
    """Read bounded GGUF metadata key-value pairs."""
    metadata: dict[str, object] = {}
    keys_of_interest = frozenset({
        "general.architecture", "general.name", "general.quantization_version",
        "llama.context_length", "mistral.context_length", "phi3.context_length",
        "gemma.context_length", "context_length",
    })
    read_count = 0
    for _ in range(min(kv_count, _MAX_METADATA_KEYS)):
        key = _read_gguf_string(f, 256)
        if key is None:
            break
        # Read value type
        vtype_bytes = f.read(4)
        if len(vtype_bytes) < 4:
            break
        vtype = struct.unpack_from("<I", vtype_bytes)[0]
        value = _read_gguf_value(f, vtype, _MAX_STRING_READ)
        if key in keys_of_interest and value is not None:
            metadata[key] = value
        read_count += 1

    return metadata
