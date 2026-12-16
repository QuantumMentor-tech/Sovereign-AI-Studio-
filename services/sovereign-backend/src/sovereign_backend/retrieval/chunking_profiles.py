"""
Versioned chunking profiles for Step 62.
"""
from __future__ import annotations

from typing import Any

DEFAULT_CHUNKING_PROFILE: dict[str, Any] = {
    "chunking_profile_id": "default-500",
    "display_name": "Default Balanced (500 tokens)",
    "profile_version": "1.0.0",
    "target_tokens": 500,
    "maximum_tokens": 750,
    "minimum_tokens": 80,
    "overlap_tokens": 75,
    "preserve_headings": True,
    "preserve_code_blocks": True,
    "preserve_tables": True,
    "preserve_lists": True,
    "format_rules": {},
    "status": "active",
}

COMPACT_CHUNKING_PROFILE: dict[str, Any] = {
    "chunking_profile_id": "compact-250",
    "display_name": "Compact Precision (250 tokens)",
    "profile_version": "1.0.0",
    "target_tokens": 250,
    "maximum_tokens": 400,
    "minimum_tokens": 50,
    "overlap_tokens": 40,
    "preserve_headings": True,
    "preserve_code_blocks": True,
    "preserve_tables": True,
    "preserve_lists": True,
    "format_rules": {},
    "status": "active",
}

BUILTIN_CHUNKING_PROFILES = {
    DEFAULT_CHUNKING_PROFILE["chunking_profile_id"]: DEFAULT_CHUNKING_PROFILE,
    COMPACT_CHUNKING_PROFILE["chunking_profile_id"]: COMPACT_CHUNKING_PROFILE,
}
