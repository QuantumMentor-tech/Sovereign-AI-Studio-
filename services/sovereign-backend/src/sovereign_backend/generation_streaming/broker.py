"""
Private generation event broker — Step 36.
Isolated from generic job-event history. Bounded subscriber queues.
Supports Last-Event-ID replay and snapshot/stream-reset recovery.
"""
from __future__ import annotations
import asyncio
import threading
import uuid
from typing import Any, Optional

from sovereign_backend.generation_streaming.buffers import PrivateRetentionStore
from sovereign_backend.generation_streaming.events import (
    GenerationEventEnvelope,
    make_generation_event,
)
from sovereign_backend.generation_streaming.models import GenerationEventType, TERMINAL_STATES
from sovereign_backend.generation_streaming.snapshots import GenerationSnapshotStore

__all__ = ["GenerationEventBroker"]

_SUBSCRIBER_QUEUE_MAX = 256


class GenerationEventBroker:
    def __init__(
        self,
        snapshot_store: GenerationSnapshotStore,
        retention_store: Optional[PrivateRetentionStore] = None,
    ) -> None:
        self._backend_session_id = str(uuid.uuid4())
        self._snapshots = snapshot_store
        self._retention = retention_store or PrivateRetentionStore()
        self._lock = threading.Lock()
        self._next_event_id = 0
        self._subscribers: set[asyncio.Queue[GenerationEventEnvelope]] = set()
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._stopped = False

    @property
    def backend_session_id(self) -> str:
        return self._backend_session_id

    @property
    def subscriber_count(self) -> int:
        with self._lock:
            return len(self._subscribers)

    def publish(
        self,
        *,
        event_type: GenerationEventType,
        generation_run_id: str,
        session_id: str,
        generation_sequence: int,
        payload: dict[str, Any],
    ) -> GenerationEventEnvelope:
        with self._lock:
            self._next_event_id += 1
            ev = make_generation_event(
                event_id=self._next_event_id,
                event_type=event_type,
                backend_session_id=self._backend_session_id,
                generation_run_id=generation_run_id,
                session_id=session_id,
                generation_sequence=generation_sequence,
                payload=payload,
            )
            if generation_run_id:
                buf = self._retention.get_or_create(generation_run_id)
                buf.append(ev)
                if event_type in ("generation.completed", "generation.cancelled", "generation.failed"):
                    buf.mark_completed()
            subs = list(self._subscribers)
            loop = self._loop

        for q in subs:
            self._enqueue_threadsafe(q, ev, loop)
        return ev

    def _enqueue_threadsafe(
        self,
        q: asyncio.Queue[GenerationEventEnvelope],
        ev: GenerationEventEnvelope,
        loop: Optional[asyncio.AbstractEventLoop],
    ) -> None:
        def _put() -> None:
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                q.put_nowait(ev)
            except asyncio.QueueFull:
                pass

        if loop is not None and loop.is_running():
            try:
                running = asyncio.get_running_loop()
                if running is loop:
                    _put()
                    return
            except RuntimeError:
                pass
            loop.call_soon_threadsafe(_put)
        else:
            _put()

    def subscribe(
        self,
        *,
        last_event_id: Optional[int] = None,
        expected_backend_session_id: Optional[str] = None,
    ) -> tuple[asyncio.Queue[GenerationEventEnvelope], list[GenerationEventEnvelope]]:
        """Register bounded subscriber and compute replay / snapshot / stream-reset events."""
        q: asyncio.Queue[GenerationEventEnvelope] = asyncio.Queue(maxsize=_SUBSCRIBER_QUEUE_MAX)
        replay: list[GenerationEventEnvelope] = []

        with self._lock:
            try:
                self._loop = asyncio.get_running_loop()
            except RuntimeError:
                pass
            self._subscribers.add(q)

            if expected_backend_session_id and expected_backend_session_id != self._backend_session_id:
                self._next_event_id += 1
                replay.append(
                    make_generation_event(
                        event_id=self._next_event_id,
                        event_type="generation.stream-reset",
                        backend_session_id=self._backend_session_id,
                        generation_run_id="",
                        session_id="",
                        generation_sequence=0,
                        payload={"reason": "backend_session_changed"},
                    )
                )
            elif last_event_id is not None:
                for snap in self._snapshots.list_active():
                    buf = self._retention.get(snap.generation_run_id)
                    if buf is None:
                        continue
                    events, gap = buf.replay_since(last_event_id)
                    if gap:
                        self._next_event_id += 1
                        replay.append(
                            make_generation_event(
                                event_id=self._next_event_id,
                                event_type="generation.snapshot",
                                backend_session_id=self._backend_session_id,
                                generation_run_id=snap.generation_run_id,
                                session_id=snap.session_id,
                                generation_sequence=snap.latest_sequence,
                                payload=snap.model_dump(),
                            )
                        )
                    else:
                        replay.extend(events)

        return q, replay

    def unsubscribe(self, q: asyncio.Queue[GenerationEventEnvelope]) -> None:
        with self._lock:
            self._subscribers.discard(q)

    async def stop(self) -> None:
        with self._lock:
            self._stopped = True
            self._subscribers.clear()

    def is_stopped(self) -> bool:
        return self._stopped
