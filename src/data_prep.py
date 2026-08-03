"""
ForgeMind Studio — data_prep.py

Phase 2, Step 5: Text Discovery and Cleaning.

This module handles the first real data pipeline stage:
  1. Discover raw .txt files in the configured input directory.
  2. Read each file safely (UTF-8 with replacement for broken chars).
  3. Clean and normalize the text.
  4. Skip files that are empty or below the minimum character threshold.
  5. Merge all valid cleaned text into one corpus file.
  6. Save a JSON cleaning report that summarises what was done.

What this module does NOT do (future steps):
  - Train a BPE tokenizer          (Step 6)
  - Generate binary .bin shards    (Step 7)
  - Build a model architecture     (Phase 3)
  - Run training or inference      (Phase 4 / Phase 5)

Run directly:
    python -m src.data_prep

Or via the CLI:
    python main.py --mode prepare-data
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import load_data_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import DataPipelineError
from src.paths import PROJECT_ROOT


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class TextFileRecord:
    """Track one discovered input file and the outcome of processing it.

    Attributes:
        path:           Relative path string shown in the report.
        status:         ``"used"``, ``"skipped"``, or ``"error"``.
        original_chars: Character count before cleaning.
        cleaned_chars:  Character count after cleaning.
        reason:         Human-readable reason when status is not ``"used"``.
    """

    path: str
    status: str                 # "used" | "skipped" | "error"
    original_chars: int = 0
    cleaned_chars: int = 0
    reason: str = ""


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a config-supplied path relative to the project root.

    Args:
        relative_path: A relative path string or Path from a config file.

    Returns:
        Path: Absolute path under PROJECT_ROOT.

    Raises:
        DataPipelineError: If the path is absolute (machine-specific).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise DataPipelineError(
            f"Absolute paths are not allowed in config files. "
            f"Found: {p}\n"
            "Use a path relative to the project root, "
            "e.g. 'data/input' instead of 'C:/Users/you/data/input'."
        )
    # Also block paths that look like Windows absolute paths on any OS
    # (e.g. "C:/something" parsed as relative on Linux/macOS)
    str_p = str(p)
    if len(str_p) >= 2 and str_p[1] in (":", "/") and str_p[0].isalpha():
        raise DataPipelineError(
            f"Absolute paths are not allowed in config files. "
            f"Found: {p}\n"
            "Use a path relative to the project root."
        )
    return (PROJECT_ROOT / p).resolve()


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------


def discover_text_files(
    input_dir: Path,
    extensions: list[str],
    recursive: bool = True,
) -> list[Path]:
    """Find all text files in *input_dir* matching *extensions*.

    Args:
        input_dir:  Directory to search.
        extensions: File extensions to include (e.g. ``[".txt"]``).
        recursive:  If ``True``, search subdirectories recursively.

    Returns:
        list[Path]: Sorted list of matching file paths.

    Raises:
        DataPipelineError: If *input_dir* does not exist, is not a directory,
                           or no matching files are found.
    """
    if not input_dir.exists():
        raise DataPipelineError(
            f"Input directory not found: {input_dir}\n"
            "Create the folder and add .txt files before running this command."
        )
    if not input_dir.is_dir():
        raise DataPipelineError(
            f"Expected a directory but found a file at: {input_dir}"
        )

    # Normalise extensions to lowercase with leading dot
    normalised_exts = {
        (ext if ext.startswith(".") else f".{ext}").lower()
        for ext in extensions
    }

    pattern_fn = input_dir.rglob if recursive else input_dir.glob
    candidates = pattern_fn("*")

    found: list[Path] = []
    for path in candidates:
        # Skip directories
        if not path.is_file():
            continue
        # Skip hidden files (.DS_Store, .gitkeep, etc.)
        if path.name.startswith("."):
            continue
        if path.suffix.lower() in normalised_exts:
            found.append(path)

    if not found:
        ext_list = ", ".join(sorted(normalised_exts))
        raise DataPipelineError(
            f"No {ext_list} files were found in {input_dir}.\n"
            "Add raw text files and run this command again."
        )

    return sorted(found)


# ---------------------------------------------------------------------------
# File reading
# ---------------------------------------------------------------------------


def read_text_file(path: Path, encoding: str = "utf-8") -> str:
    """Read a text file with graceful handling of broken characters.

    Args:
        path:     Path to the file to read.
        encoding: Character encoding to use (default ``"utf-8"``).

    Returns:
        str: Raw file contents.

    Raises:
        DataPipelineError: If the file cannot be opened or read.
    """
    try:
        return path.read_text(encoding=encoding, errors="replace")
    except OSError as exc:
        raise DataPipelineError(
            f"Cannot read file '{path}': {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Text cleaning
# ---------------------------------------------------------------------------


def clean_text(
    text: str,
    *,
    normalize_line_endings: bool = True,
    remove_null_bytes: bool = True,
    collapse_excess_whitespace: bool = True,
    preserve_paragraph_breaks: bool = True,
) -> str:
    """Clean and normalise raw text from a single source file.

    Cleaning operations (each controlled by its flag):
      - Remove null bytes (``\\x00``).
      - Strip the UTF-8 BOM marker (``\\ufeff``).
      - Normalise Windows/old-Mac line endings to ``\\n``.
      - Replace tabs with single spaces.
      - Strip trailing whitespace from every line.
      - Collapse runs of 2+ internal spaces within a line to one space.
      - Collapse 3+ consecutive newlines to exactly 2 (paragraph break).
      - Strip leading/trailing whitespace from the whole result.

    What this function deliberately does NOT do:
      - Remove punctuation
      - Lowercase text
      - Remove digits or non-ASCII characters
      - Collapse everything into a single long line

    Args:
        text:                     Raw text to clean.
        normalize_line_endings:   Normalise ``\\r\\n`` / ``\\r`` to ``\\n``.
        remove_null_bytes:        Strip ``\\x00`` characters.
        collapse_excess_whitespace: Collapse repeated internal spaces.
        preserve_paragraph_breaks: Keep double newlines; collapse 3+→2.

    Returns:
        str: Cleaned text.
    """
    # 1. Remove null bytes
    if remove_null_bytes:
        text = text.replace("\x00", "")

    # 2. Strip BOM
    text = text.replace("\ufeff", "")

    # 3. Normalise line endings
    if normalize_line_endings:
        text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 4. Replace tabs with spaces
    text = text.replace("\t", " ")

    # 5. Per-line cleanup
    lines = text.split("\n")
    cleaned_lines: list[str] = []
    for line in lines:
        # Strip trailing whitespace
        line = line.rstrip()
        # Collapse internal runs of 2+ spaces
        if collapse_excess_whitespace:
            line = re.sub(r" {2,}", " ", line)
        # Strip leading whitespace from the line
        line = line.lstrip()
        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    # 6. Handle paragraph breaks / whitespace collapsing
    if preserve_paragraph_breaks:
        # Collapse 3+ consecutive newlines to exactly 2
        text = re.sub(r"\n{3,}", "\n\n", text)
    else:
        # Collapse all whitespace (including newlines) into single spaces
        text = re.sub(r"\s+", " ", text)

    # 7. Final strip
    return text.strip()


# ---------------------------------------------------------------------------
# Per-file processor
# ---------------------------------------------------------------------------


def process_single_file(
    path: Path,
    config: dict[str, Any],
) -> tuple[str | None, TextFileRecord]:
    """Read, clean, and evaluate one input file.

    This function never raises — errors are captured in the returned
    ``TextFileRecord`` so the pipeline can continue processing other files.

    Args:
        path:   Absolute path to the source file.
        config: Loaded data_config dict (provides cleaning flags and thresholds).

    Returns:
        tuple:
            - ``str | None``: Cleaned text if the file is usable, else ``None``.
            - ``TextFileRecord``: Processing record for the report.
    """
    # Build a portable relative path string for the report
    try:
        rel = str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        rel = str(path)

    encoding: str = config.get("encoding", "utf-8")
    min_chars: int = config.get("min_text_chars", 20)

    # Read
    try:
        raw = read_text_file(path, encoding=encoding)
    except DataPipelineError as exc:
        return None, TextFileRecord(
            path=rel,
            status="error",
            reason=f"read_error: {exc}",
        )

    original_chars = len(raw)

    # Clean
    cleaned = clean_text(
        raw,
        normalize_line_endings=config.get("normalize_line_endings", True),
        remove_null_bytes=config.get("remove_null_bytes", True),
        collapse_excess_whitespace=config.get("collapse_excess_whitespace", True),
        preserve_paragraph_breaks=config.get("preserve_paragraph_breaks", True),
    )
    cleaned_chars = len(cleaned)

    # Validate
    if cleaned_chars == 0:
        return None, TextFileRecord(
            path=rel,
            status="skipped",
            original_chars=original_chars,
            cleaned_chars=0,
            reason="empty_after_cleaning",
        )

    if cleaned_chars < min_chars:
        return None, TextFileRecord(
            path=rel,
            status="skipped",
            original_chars=original_chars,
            cleaned_chars=cleaned_chars,
            reason=(
                f"below_min_text_chars "
                f"(cleaned={cleaned_chars}, min={min_chars})"
            ),
        )

    return cleaned, TextFileRecord(
        path=rel,
        status="used",
        original_chars=original_chars,
        cleaned_chars=cleaned_chars,
        reason="",
    )


# ---------------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------------


def write_clean_corpus(
    cleaned_documents: list[str],
    output_path: Path,
) -> None:
    """Write all cleaned documents to a single UTF-8 corpus file.

    Documents are separated by exactly two newlines. No file paths,
    metadata, or report content are written into the corpus.

    Args:
        cleaned_documents: Non-empty list of cleaned text strings.
        output_path:       Destination file path.

    Raises:
        DataPipelineError: If the document list is empty.
    """
    if not cleaned_documents:
        raise DataPipelineError(
            "No usable text was found after cleaning. "
            "The corpus cannot be written.\n"
            "Check data/processed/cleaning_report.json to see why files were skipped."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    corpus = "\n\n".join(cleaned_documents)
    output_path.write_text(corpus, encoding="utf-8")


def write_cleaning_report(
    records: list[TextFileRecord],
    report_path: Path,
    clean_corpus_path: Path,
) -> None:
    """Save a JSON cleaning report summarising the pipeline run.

    Args:
        records:           One :class:`TextFileRecord` per discovered file.
        report_path:       Destination path for the JSON report.
        clean_corpus_path: Path to the corpus file (stored as relative string).
    """
    report_path.parent.mkdir(parents=True, exist_ok=True)

    used    = [r for r in records if r.status == "used"]
    skipped = [r for r in records if r.status == "skipped"]
    errors  = [r for r in records if r.status == "error"]

    # Use relative path for corpus so the report is portable
    try:
        corpus_rel = str(clean_corpus_path.relative_to(PROJECT_ROOT))
    except ValueError:
        corpus_rel = str(clean_corpus_path)

    report: dict[str, Any] = {
        "project_name":        "ForgeMind Studio",
        "engine_name":         "NanoText-Core",
        "created_at":          datetime.now(timezone.utc).isoformat(),
        "total_files_seen":    len(records),
        "files_used":          len(used),
        "files_skipped":       len(skipped),
        "files_with_errors":   len(errors),
        "total_original_chars": sum(r.original_chars for r in records),
        "total_cleaned_chars":  sum(r.cleaned_chars  for r in records),
        "clean_corpus_path":   corpus_rel,
        "records":             [asdict(r) for r in records],
    }

    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Main pipeline entry point
# ---------------------------------------------------------------------------


def run_text_cleaning_pipeline() -> dict[str, Any]:
    """Discover, read, clean, and write a corpus from raw input text files.

    Steps:
        1. Load ``config/data_config.json``.
        2. Resolve all configured paths.
        3. Discover ``.txt`` files in the input directory.
        4. Process each file (read → clean → validate).
        5. Write ``data/processed/corpus_clean.txt``.
        6. Write ``data/processed/cleaning_report.json``.
        7. Print a summary table and status messages.

    Returns:
        dict: Summary of the pipeline run (mirroring the report fields).

    Raises:
        DataPipelineError: On unrecoverable configuration or I/O errors.
    """
    safe_print_step("data", "Text Discovery and Cleaning")

    # ------------------------------------------------------------------
    # Load config
    # ------------------------------------------------------------------
    try:
        config = load_data_config()
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to load data config: {exc}\n"
            "Run 'python main.py --check-config' to diagnose config issues."
        ) from exc

    # ------------------------------------------------------------------
    # Resolve paths
    # ------------------------------------------------------------------
    input_dir        = resolve_project_path(config["input_dir"])
    corpus_out_path  = resolve_project_path(config["clean_corpus_path"])
    report_out_path  = resolve_project_path(
        str(Path(config.get("processed_dir", "data/processed")) / "cleaning_report.json")
    )

    extensions: list[str] = config.get("file_extensions", [".txt"])
    recursive:  bool      = config.get("recursive_scan", True)

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------
    print_info(f"Scanning for text files in:  {input_dir}")

    text_files = discover_text_files(input_dir, extensions, recursive)
    print_info(f"Discovered {len(text_files)} file(s) to process.")

    # ------------------------------------------------------------------
    # Per-file processing
    # ------------------------------------------------------------------
    cleaned_documents: list[str] = []
    records: list[TextFileRecord] = []

    for file_path in text_files:
        cleaned, record = process_single_file(file_path, config)
        records.append(record)

        if record.status == "used" and cleaned is not None:
            cleaned_documents.append(cleaned)
        elif record.status == "skipped":
            print_warning(
                f"Skipped: {record.path}  ({record.reason})"
            )
        elif record.status == "error":
            print_error(
                f"Error reading file: {record.path}",
                tip=record.reason,
            )

    # ------------------------------------------------------------------
    # Write outputs
    # ------------------------------------------------------------------
    write_clean_corpus(cleaned_documents, corpus_out_path)
    write_cleaning_report(records, report_out_path, corpus_out_path)

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    used_count    = sum(1 for r in records if r.status == "used")
    skipped_count = sum(1 for r in records if r.status == "skipped")
    error_count   = sum(1 for r in records if r.status == "error")
    total_orig    = sum(r.original_chars for r in records)
    total_clean   = sum(r.cleaned_chars  for r in records)

    # Relative display paths
    try:
        corpus_display = str(corpus_out_path.relative_to(PROJECT_ROOT))
    except ValueError:
        corpus_display = str(corpus_out_path)

    try:
        report_display = str(report_out_path.relative_to(PROJECT_ROOT))
    except ValueError:
        report_display = str(report_out_path)

    print_config_table(
        "Text Cleaning Summary",
        {
            "Input directory":    str(input_dir.relative_to(PROJECT_ROOT)
                                      if input_dir.is_relative_to(PROJECT_ROOT)
                                      else input_dir),
            "Discovered files":   len(text_files),
            "Used files":         used_count,
            "Skipped files":      skipped_count,
            "Error files":        error_count,
            "Original chars":     total_orig,
            "Cleaned chars":      total_clean,
            "Clean corpus":       corpus_display,
            "Cleaning report":    report_display,
        },
    )

    print_success("Text discovery and cleaning completed successfully.")

    print_warning(
        "Tokenizer training and binary shard generation are not implemented "
        "in this step. They will be added in the next Phase 2 steps."
    )

    return {
        "total_files_seen":    len(text_files),
        "files_used":          used_count,
        "files_skipped":       skipped_count,
        "files_with_errors":   error_count,
        "total_original_chars": total_orig,
        "total_cleaned_chars":  total_clean,
        "clean_corpus_path":   corpus_display,
        "cleaning_report_path": report_display,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run the text cleaning pipeline and return an exit code.

    Returns:
        int: 0 on success, 1 on error.
    """
    try:
        run_text_cleaning_pipeline()
        return 0
    except DataPipelineError as exc:
        print_error(str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            f"Unexpected error: {exc}",
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
