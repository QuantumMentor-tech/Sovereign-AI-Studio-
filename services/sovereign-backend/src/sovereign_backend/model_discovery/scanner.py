"""
Bounded model discovery scanner — Step 32.
Starts from one canonicalized root. Enforces all limits.
Rejects symlinks. Never traverses outside root.
"""
from __future__ import annotations
import logging
import os
import time
from pathlib import Path
from typing import Optional, Iterator, TYPE_CHECKING

from sovereign_backend.model_discovery.limits import (
    MAX_DIRECTORY_DEPTH, MAX_VISITED_ENTRIES, MAX_DETECTED_CANDIDATES,
    MAX_SCAN_DURATION_SECONDS, MAX_FILENAME_LENGTH,
)
from sovereign_backend.model_discovery.path_policy import (
    is_symlink_or_junction, is_within_root, safe_display_name, is_hidden,
    validate_scan_root, PathPolicyError,
)
from sovereign_backend.model_discovery.detector_registry import DetectorRegistry

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

__all__ = ["DiscoveryScanner", "ScanResult", "ScanCandidate"]

logger = logging.getLogger(__name__)


class ScanCandidate:
    def __init__(
        self,
        path: Path,
        safe_name: str,
        source_kind: str,
        detected_meta: dict,
    ) -> None:
        self.path = path            # private — never returned to renderer
        self.safe_name = safe_name
        self.source_kind = source_kind
        self.detected_meta = detected_meta


class ScanResult:
    def __init__(self) -> None:
        self.candidates: list[ScanCandidate] = []
        self.visited_entry_count: int = 0
        self.warning_count: int = 0
        self.warnings: list[str] = []
        self.reached_limit: bool = False
        self.timed_out: bool = False
        self.cancelled: bool = False

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg[:256])
        self.warning_count += 1


class DiscoveryScanner:
    """Bounded filesystem scanner for model discovery."""

    def __init__(self, registry: DetectorRegistry) -> None:
        self._registry = registry

    def scan_single_file(
        self,
        file_path: Path,
        ctx: Optional["ExecutionContext"] = None,
    ) -> ScanResult:
        """Scan a single file selection."""
        result = ScanResult()

        # Validate
        if is_symlink_or_junction(file_path):
            result.add_warning("Selected file is a symbolic link — rejected.")
            return result

        if not file_path.is_file():
            result.add_warning("Selected path is not a file.")
            return result

        name = file_path.name
        if len(name) > MAX_FILENAME_LENGTH:
            result.add_warning("Filename too long.")
            return result

        result.visited_entry_count = 1

        detector = self._registry.detect_file(file_path)
        if detector is None:
            result.add_warning(f"No detector matched: {file_path.suffix}")
            return result

        if ctx and ctx.is_cancellation_requested():
            result.cancelled = True
            return result

        meta = None
        try:
            meta = detector.inspect(file_path)
        except Exception as exc:
            result.add_warning(f"Detector error: {type(exc).__name__}")

        if meta is not None:
            candidate = ScanCandidate(
                path=file_path,
                safe_name=safe_display_name(file_path),
                source_kind="single-file",
                detected_meta=meta,
            )
            result.candidates.append(candidate)

        return result

    def scan_directory(
        self,
        root: Path,
        ctx: Optional["ExecutionContext"] = None,
        progress_callback=None,
    ) -> ScanResult:
        """
        Scan a directory tree for model candidates.
        Enforces all limits. Rejects symlinks. Never traverses outside root.
        """
        result = ScanResult()

        try:
            canonical_root = validate_scan_root(root)
        except PathPolicyError as exc:
            result.add_warning(f"Root validation failed: {exc.safe_message}")
            return result

        start_time = time.monotonic()
        visited = 0
        detected = 0

        # Check cancellation before starting
        if ctx and ctx.is_cancellation_requested():
            result.cancelled = True
            return result

        # First check if root itself is a Transformers package or sharded safetensors
        dir_detector = self._registry.detect_directory(canonical_root)
        if dir_detector is not None:
            try:
                meta = dir_detector.inspect(canonical_root)
            except Exception as exc:
                result.add_warning(f"Directory detector error: {type(exc).__name__}")
                meta = None
            if meta is not None:
                candidate = ScanCandidate(
                    path=canonical_root,
                    safe_name=safe_display_name(canonical_root, canonical_root),
                    source_kind="directory",
                    detected_meta=meta,
                )
                result.candidates.append(candidate)
                detected += 1

        # Walk the directory tree
        for entry_path, entry_depth, is_dir in self._walk_bounded(canonical_root, canonical_root):
            # Time limit
            if time.monotonic() - start_time > MAX_SCAN_DURATION_SECONDS:
                result.timed_out = True
                result.add_warning("Scan time limit reached.")
                break

            # Entry count limit
            visited += 1
            if visited > MAX_VISITED_ENTRIES:
                result.reached_limit = True
                result.add_warning("Visited entry limit reached.")
                break

            # Candidate limit
            if detected >= MAX_DETECTED_CANDIDATES:
                result.reached_limit = True
                result.add_warning("Detected candidate limit reached.")
                break

            # Cancellation
            if ctx and ctx.is_cancellation_requested():
                result.cancelled = True
                break

            if is_dir:
                # Check if subdirectory is a model package
                sub_detector = self._registry.detect_directory(entry_path)
                if sub_detector is not None:
                    try:
                        meta = sub_detector.inspect(entry_path)
                    except Exception as exc:
                        result.add_warning(f"Dir detector error: {type(exc).__name__}")
                        meta = None
                    if meta is not None:
                        candidate = ScanCandidate(
                            path=entry_path,
                            safe_name=safe_display_name(entry_path, canonical_root),
                            source_kind="directory",
                            detected_meta=meta,
                        )
                        result.candidates.append(candidate)
                        detected += 1
            else:
                # Check if file is a model
                file_detector = self._registry.detect_file(entry_path)
                if file_detector is not None:
                    try:
                        meta = file_detector.inspect(entry_path)
                    except Exception as exc:
                        result.add_warning(f"File detector error: {type(exc).__name__}")
                        meta = None
                    if meta is not None:
                        candidate = ScanCandidate(
                            path=entry_path,
                            safe_name=safe_display_name(entry_path, canonical_root),
                            source_kind="single-file",
                            detected_meta=meta,
                        )
                        result.candidates.append(candidate)
                        detected += 1

            # Progress callback
            if progress_callback and visited % 100 == 0:
                try:
                    progress_callback(visited, detected)
                except Exception:
                    pass

        result.visited_entry_count = visited
        return result

    def _walk_bounded(
        self,
        root: Path,
        canonical_root: Path,
    ) -> Iterator[tuple[Path, int, bool]]:
        """
        Yield (path, depth, is_dir) for entries within root.
        Respects depth limit. Rejects symlinks and junctions.
        """
        try:
            stack: list[tuple[Path, int]] = [(root, 0)]
            while stack:
                current, depth = stack.pop()
                if depth > MAX_DIRECTORY_DEPTH:
                    continue
                try:
                    entries = list(os.scandir(str(current)))
                except PermissionError:
                    continue
                except OSError:
                    continue

                for entry in entries:
                    entry_path = Path(entry.path)

                    # Boundary check
                    if not is_within_root(entry_path, canonical_root):
                        continue

                    # Symlink/junction rejection
                    if is_symlink_or_junction(entry_path):
                        continue

                    # Filename length check
                    if len(entry_path.name) > MAX_FILENAME_LENGTH:
                        continue

                    is_dir = entry.is_dir(follow_symlinks=False)

                    if is_dir:
                        if is_hidden(entry_path):
                            continue
                        yield entry_path, depth + 1, True
                        if depth + 1 < MAX_DIRECTORY_DEPTH:
                            stack.append((entry_path, depth + 1))
                    else:
                        yield entry_path, depth, False

        except Exception:
            pass
