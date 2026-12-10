"""
Authoritative in-memory generation snapshot store + non-text SQLite metadata — Step 36.
Never persists delta text or partial output to SQLite.
"""
from __future__ import annotations
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.generation_streaming.models import (
    GenerationSnapshot,
    GenerationState,
    OUTPUT_LIMITS,
    TERMINAL_STATES,
)

__all__ = ["GenerationSnapshotStore"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class GenerationSnapshotStore:
    def __init__(self, db_path: Optional[Path] = None, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._lock = threading.Lock()
        self._snapshots: dict[str, GenerationSnapshot] = {}

    def create(self, *, generation_run_id: str, session_id: str) -> GenerationSnapshot:
        now = _now()
        snap = GenerationSnapshot(
            generation_run_id=generation_run_id,
            session_id=session_id,
            state="queued",
            assembled_text="",
            latest_sequence=0,
            started_at=None,
            updated_at=now,
        )
        with self._lock:
            self._snapshots[generation_run_id] = snap
        self._persist_metadata(snap)
        return snap

    def get(self, generation_run_id: str) -> Optional[GenerationSnapshot]:
        with self._lock:
            return self._snapshots.get(generation_run_id)

    def update(
        self,
        generation_run_id: str,
        *,
        state: Optional[GenerationState] = None,
        append_text: Optional[str] = None,
        latest_sequence: Optional[int] = None,
        started_at: Optional[str] = None,
        finish_reason: Optional[str] = None,
        generated_token_count: Optional[int] = None,
        time_to_first_token_ms: Optional[int] = None,
        tokens_per_second: Optional[float] = None,
        safe_error: Optional[str] = None,
    ) -> Optional[GenerationSnapshot]:
        with self._lock:
            cur = self._snapshots.get(generation_run_id)
            if cur is None:
                return None
            new_state = state or cur.state
            # Completed must never transition to cancelled
            if cur.state in TERMINAL_STATES and new_state != cur.state:
                return cur

            assembled = cur.assembled_text
            if append_text:
                candidate = assembled + append_text
                max_bytes = OUTPUT_LIMITS["max_assembled_utf8_bytes"]
                enc = candidate.encode("utf-8")
                if len(enc) > max_bytes:
                    candidate = enc[:max_bytes].decode("utf-8", errors="ignore")
                assembled = candidate

            updated = GenerationSnapshot(
                generation_run_id=cur.generation_run_id,
                session_id=cur.session_id,
                state=new_state,
                assembled_text=assembled,
                latest_sequence=latest_sequence if latest_sequence is not None else cur.latest_sequence,
                started_at=started_at if started_at is not None else cur.started_at,
                updated_at=_now(),
                finish_reason=finish_reason if finish_reason is not None else cur.finish_reason,
                generated_token_count=(
                    generated_token_count if generated_token_count is not None else cur.generated_token_count
                ),
                time_to_first_token_ms=(
                    time_to_first_token_ms if time_to_first_token_ms is not None else cur.time_to_first_token_ms
                ),
                tokens_per_second=(
                    tokens_per_second if tokens_per_second is not None else cur.tokens_per_second
                ),
                safe_error=safe_error if safe_error is not None else cur.safe_error,
            )
            self._snapshots[generation_run_id] = updated

        self._persist_metadata(updated)
        return updated

    def list_active(self) -> list[GenerationSnapshot]:
        with self._lock:
            return [s for s in self._snapshots.values() if s.state not in TERMINAL_STATES]

    def _persist_metadata(self, snap: GenerationSnapshot) -> None:
        """Persist non-text stream metrics to SQLite when DB is configured."""
        if self._db_path is None or not self._db_path.exists():
            return
        try:
            completed_at = snap.updated_at if snap.state in TERMINAL_STATES else None
            with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
                conn.execute(
                    """
                    INSERT INTO sovereign_generation_stream_metadata (
                        generation_run_id, latest_sequence, time_to_first_token_ms,
                        tokens_per_second, generated_token_count, output_character_count,
                        stream_status, stream_started_at, stream_completed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(generation_run_id) DO UPDATE SET
                        latest_sequence = excluded.latest_sequence,
                        time_to_first_token_ms = COALESCE(excluded.time_to_first_token_ms, sovereign_generation_stream_metadata.time_to_first_token_ms),
                        tokens_per_second = COALESCE(excluded.tokens_per_second, sovereign_generation_stream_metadata.tokens_per_second),
                        generated_token_count = COALESCE(excluded.generated_token_count, sovereign_generation_stream_metadata.generated_token_count),
                        output_character_count = excluded.output_character_count,
                        stream_status = excluded.stream_status,
                        stream_started_at = COALESCE(excluded.stream_started_at, sovereign_generation_stream_metadata.stream_started_at),
                        stream_completed_at = COALESCE(excluded.stream_completed_at, sovereign_generation_stream_metadata.stream_completed_at)
                    """,
                    (
                        snap.generation_run_id,
                        snap.latest_sequence,
                        snap.time_to_first_token_ms,
                        snap.tokens_per_second,
                        snap.generated_token_count,
                        len(snap.assembled_text),
                        snap.state,
                        snap.started_at,
                        completed_at,
                    ),
                )
        except Exception:
            # Metadata persistence must never crash an active stream
            pass
