"""
Bounded internal unified-diff parser for Step 52 (`workspace.propose-apply-patch`).
Never calls external `patch` commands.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from sovereign_backend.workspace_tools.models import MAX_PATCH_BYTES, MAX_PATCH_FILES

_HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class PatchParseError(ValueError):
    """Raised when a unified diff violates safety or format constraints."""


@dataclass(frozen=True)
class ParsedFilePatch:
    relative_path: str
    hunks: list[tuple[int, list[str]]]


def parse_unified_patch(patch_text: str) -> list[ParsedFilePatch]:
    if not patch_text or len(patch_text.encode("utf-8")) > MAX_PATCH_BYTES:
        raise PatchParseError(f"Patch size must be 1 byte to {MAX_PATCH_BYTES} bytes.")

    lines = patch_text.splitlines()
    files: list[ParsedFilePatch] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith(("GIT binary patch", "rename from", "rename to", "new file mode", "deleted file mode")):
            raise PatchParseError("Binary, mode-change, and rename headers are prohibited.")
        if line.startswith("--- "):
            if i + 1 >= len(lines) or not lines[i + 1].startswith("+++ "):
                raise PatchParseError("Malformed diff header.")
            old_p = lines[i][4:].strip().removeprefix("a/")
            new_p = lines[i + 1][4:].strip().removeprefix("b/")
            if old_p != new_p:
                raise PatchParseError("Cross-file or rename patches are prohibited.")
            i += 2
            hunks: list[tuple[int, list[str]]] = []
            while i < len(lines) and not lines[i].startswith("--- "):
                if lines[i].startswith("@@ "):
                    m = _HUNK_RE.match(lines[i])
                    if not m:
                        raise PatchParseError("Invalid hunk header.")
                    old_start = int(m.group(1))
                    i += 1
                    hunk_lines: list[str] = []
                    while i < len(lines) and not lines[i].startswith(("@@ ", "--- ")):
                        if not lines[i].startswith((" ", "+", "-")):
                            raise PatchParseError("Invalid hunk line prefix.")
                        hunk_lines.append(lines[i])
                        i += 1
                    hunks.append((old_start, hunk_lines))
                else:
                    i += 1
            files.append(ParsedFilePatch(relative_path=new_p, hunks=hunks))
            if len(files) > MAX_PATCH_FILES:
                raise PatchParseError(f"Patch exceeds maximum {MAX_PATCH_FILES} files.")
        else:
            i += 1

    if not files:
        raise PatchParseError("No valid file diffs found in patch.")
    return files


def apply_parsed_hunks(original_text: str, hunks: list[tuple[int, list[str]]]) -> str:
    orig_lines = original_text.splitlines()
    result: list[str] = []
    cursor = 0
    for old_start, hunk_lines in hunks:
        target_idx = max(0, old_start - 1)
        if target_idx < cursor or target_idx > len(orig_lines):
            raise PatchParseError("Hunk offset out of range.")
        result.extend(orig_lines[cursor:target_idx])
        idx = target_idx
        for hl in hunk_lines:
            tag = hl[0]
            content = hl[1:]
            if tag == " ":
                if idx >= len(orig_lines) or orig_lines[idx] != content:
                    raise PatchParseError("Hunk context mismatch.")
                result.append(orig_lines[idx])
                idx += 1
            elif tag == "-":
                if idx >= len(orig_lines) or orig_lines[idx] != content:
                    raise PatchParseError("Hunk removal mismatch.")
                idx += 1
            elif tag == "+":
                result.append(content)
        cursor = idx
    result.extend(orig_lines[cursor:])
    trailing_nl = "\n" if original_text.endswith("\n") else ""
    return "\n".join(result) + trailing_nl
