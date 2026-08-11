"""
Runtime execution limits — Step 33.
All limits are enforced by the coordinator. None may be overridden by renderer.
"""
from __future__ import annotations

__all__ = [
    "MAX_PROMPT_CHARS", "MAX_NEW_TOKENS", "MIN_TEMPERATURE", "MAX_TEMPERATURE",
    "EXECUTION_TIMEOUT_SECONDS", "MAX_OUTPUT_BYTES", "PROBE_TIMEOUT_SECONDS",
    "MAX_SIMULTANEOUS_INFERENCE_JOBS", "MAX_PREPARED_BINDINGS",
]

MAX_PROMPT_CHARS: int = 4_000
MAX_NEW_TOKENS: int = 128
MIN_TEMPERATURE: float = 0.0
MAX_TEMPERATURE: float = 2.0
EXECUTION_TIMEOUT_SECONDS: float = 120.0
MAX_OUTPUT_BYTES: int = 1 * 1024 * 1024   # 1 MiB
PROBE_TIMEOUT_SECONDS: float = 2.0
MAX_SIMULTANEOUS_INFERENCE_JOBS: int = 1
MAX_PREPARED_BINDINGS: int = 1
