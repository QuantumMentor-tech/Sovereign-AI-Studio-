"""
Discovery scan limits — Step 32.
All limits are enforced at the scanner level. None may be overridden by renderer input.
"""
from __future__ import annotations

__all__ = [
    "MAX_DIRECTORY_DEPTH", "MAX_VISITED_ENTRIES", "MAX_DETECTED_CANDIDATES",
    "MAX_SCAN_DURATION_SECONDS", "MAX_METADATA_FILE_BYTES", "MAX_GGUF_HEADER_BYTES",
    "MAX_FILENAME_LENGTH", "MAX_SAFE_DISPLAY_SEGMENTS",
]

MAX_DIRECTORY_DEPTH: int = 4
MAX_VISITED_ENTRIES: int = 10_000
MAX_DETECTED_CANDIDATES: int = 500
MAX_SCAN_DURATION_SECONDS: float = 30.0
MAX_METADATA_FILE_BYTES: int = 4 * 1024 * 1024      # 4 MiB
MAX_GGUF_HEADER_BYTES: int = 16 * 1024 * 1024       # 16 MiB
MAX_FILENAME_LENGTH: int = 255
MAX_SAFE_DISPLAY_SEGMENTS: int = 2
