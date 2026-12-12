"""
Fixed-text workspace search tool (`workspace.search-text`) for Step 52.
User-provided regular expressions are prohibited.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.workspace_tools.models import (
    MAX_SEARCH_EXTENSIONS,
    MAX_SEARCH_FILES,
    MAX_SEARCH_QUERY_CHARS,
    MAX_SEARCH_RESULTS,
    MAX_SEARCH_TOTAL_BYTES,
    MAX_TEXT_READ_BYTES,
)
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import (
    contains_secret_signature,
    is_protected_relative_path,
)
from sovereign_backend.workspace_tools.symlink_policy import is_reparse_or_symlink
from sovereign_backend.workspace_tools.text_detection import (
    compute_bytes_digest,
    decode_utf8_text,
)


def workspace_search_text(
    root_canonical_path: str,
    *,
    query: str,
    relative_path: str = "",
    case_sensitive: bool = True,
    extensions: list[str] | None = None,
) -> dict[str, Any]:
    if not query or len(query) > MAX_SEARCH_QUERY_CHARS:
        raise ValueError(f"query must be 1 to {MAX_SEARCH_QUERY_CHARS} characters.")
    if extensions and len(extensions) > MAX_SEARCH_EXTENSIONS:
        raise ValueError(f"Maximum {MAX_SEARCH_EXTENSIONS} extension filters allowed.")

    ext_set = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in (extensions or [])}
    norm_rel, base = resolve_confined_path(root_canonical_path, relative_path, allow_empty=True)
    if not base.exists() or not base.is_dir():
        raise FileNotFoundError("Search base directory does not exist.")

    needle = query if case_sensitive else query.lower()
    matches: list[dict[str, Any]] = []
    files_scanned = 0
    bytes_scanned = 0
    truncated = False

    def walk(cur: Path, cur_rel: str) -> None:
        nonlocal files_scanned, bytes_scanned, truncated
        if truncated:
            return
        for child in sorted(cur.iterdir(), key=lambda p: p.name.lower()):
            if truncated or is_reparse_or_symlink(child):
                continue
            rel = f"{cur_rel}/{child.name}" if cur_rel else child.name
            if is_protected_relative_path(rel):
                continue
            if child.is_dir():
                walk(child, rel)
                continue
            if not child.is_file():
                continue
            if ext_set and child.suffix.lower() not in ext_set:
                continue
            if files_scanned >= MAX_SEARCH_FILES:
                truncated = True
                return
            size = child.stat().st_size
            if size > MAX_TEXT_READ_BYTES:
                continue
            if bytes_scanned + size > MAX_SEARCH_TOTAL_BYTES:
                truncated = True
                return
            files_scanned += 1
            bytes_scanned += size
            data = child.read_bytes()
            try:
                text = decode_utf8_text(data)
            except Exception:
                continue
            if contains_secret_signature(text):
                continue
            digest = compute_bytes_digest(data)
            for idx, line in enumerate(text.splitlines(), start=1):
                hay = line if case_sensitive else line.lower()
                pos = hay.find(needle)
                if pos != -1:
                    matches.append({
                        "relative_path": rel,
                        "line_number": idx,
                        "safe_line_excerpt": line[:300],
                        "match_start": pos,
                        "match_end": pos + len(needle),
                        "revision_digest": digest,
                    })
                    if len(matches) >= MAX_SEARCH_RESULTS:
                        truncated = True
                        return

    walk(base, norm_rel)
    return {
        "matches": matches,
        "files_scanned": files_scanned,
        "truncated": truncated,
    }
