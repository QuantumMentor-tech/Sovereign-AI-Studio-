"""
Event broker — Step 23.
Bounded in-memory event history. Bounded subscriber queues.
Monotonic event IDs. Heartbeats. No persistence. No external service.
"""
from __future__ import annotations
import asyncio
import logging
from collections import deque
from typing import Any

from sovereign_backend.events.models import (
    EventType, JobEventEnvelope, BackendSessionId,
)

logger = logging.getLogger(__name__)

MAX_EVENT_HISTORY = 1_000
MAX_SUBSCRIBER_QUEUE = 256
HEARTBEAT_INTERVAL_SECONDS = 15

__all__ = ["EventBroker"]


class EventBroker:
    """
    Central event broker. One instance per FastAPI application.
    Owns monotonic event IDs, bounded history, and subscriber queues.
    """

    def __init__(self) -> None:
        self._next_id: int = 1
        self._history: deque[JobEventEnvelope] = deque(maxlen=MAX_EVENT_HISTORY)
        self._subscribers: list[asyncio.Queue[JobEventEnvelope | None]] = []
        self._heartbeat_task: asyncio.Task[None] | None = None
        self._session_id = BackendSessionId.get()

    @property
    def session_id(self) -> str:
        return self._session_id

    def publish(
        self,
        event_type: EventType,
        job_id: str | None = None,
        job_revision: int | None = None,
        payload: dict[str, Any] | None = None,
    ) -> JobEventEnvelope:
        """Create and publish a new event. Returns the created envelope."""
        event_id = self._next_id
        self._next_id += 1

        envelope = JobEventEnvelope(
            event_id=event_id,
            event_type=event_type,
            backend_session_id=self._session_id,
            job_id=job_id,
            job_revision=job_revision,
            payload=payload or {},
        )

        self._history.append(envelope)
        self._dispatch(envelope)
        return envelope

    def subscribe(self) -> asyncio.Queue[JobEventEnvelope | None]:
        """Create a new subscriber queue. Caller must call unsubscribe on disconnect."""
        q: asyncio.Queue[JobEventEnvelope | None] = asyncio.Queue(maxsize=MAX_SUBSCRIBER_QUEUE)
        self._subscribers.append(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[JobEventEnvelope | None]) -> None:
        """Remove a subscriber queue."""
        try:
            self._subscribers.remove(q)
        except ValueError:
            pass

    def replay_since(self, last_event_id: int | None) -> list[JobEventEnvelope]:
        """
        Return events newer than last_event_id.
        If last_event_id is older than history, return empty (caller should reset).
        """
        if last_event_id is None:
            return []

        events = list(self._history)
        if not events:
            return []

        # If requested ID is older than our oldest retained event, signal reset needed
        oldest = events[0].event_id
        if last_event_id < oldest - 1:
            return []  # Caller must emit stream.reset

        return [e for e in events if e.event_id > last_event_id]

    def needs_reset(self, last_event_id: int | None, session_id: str | None) -> bool:
        """Return True when the client must reconcile (session changed or gap)."""
        if session_id is not None and session_id != self._session_id:
            return True
        if last_event_id is not None and last_event_id > 0:
            events = list(self._history)
            if events:
                oldest = events[0].event_id
                # Gap: client's last event is older than what we still have
                if last_event_id < oldest:
                    return True
        return False

    def _dispatch(self, envelope: JobEventEnvelope) -> None:
        """Dispatch to all subscribers. Slow subscribers get their queue closed."""
        closed: list[asyncio.Queue[JobEventEnvelope | None]] = []
        for q in list(self._subscribers):
            if q.full():
                # Signal stream reset to the slow subscriber and remove it
                try:
                    q.put_nowait(None)  # None = stream-reset sentinel
                except asyncio.QueueFull:
                    pass
                closed.append(q)
                logger.warning('{"event": "subscriber_queue_full_closed"}')
            else:
                try:
                    q.put_nowait(envelope)
                except asyncio.QueueFull:
                    closed.append(q)

        for q in closed:
            self.unsubscribe(q)

    async def start_heartbeat(self) -> None:
        """Start the heartbeat publisher task."""
        if self._heartbeat_task is not None:
            return
        self._heartbeat_task = asyncio.create_task(
            self._heartbeat_loop(), name="event-broker-heartbeat"
        )
        if hasattr(self._heartbeat_task, 'set_name'):
            pass
        # unref so heartbeat doesn't keep loop alive
        # (no direct unref on asyncio.Task — handled via stop)

    async def stop(self) -> None:
        """Stop heartbeat and close all subscribers."""
        if self._heartbeat_task is not None:
            self._heartbeat_task.cancel()
            await asyncio.gather(self._heartbeat_task, return_exceptions=True)
            self._heartbeat_task = None

        for q in list(self._subscribers):
            try:
                q.put_nowait(None)  # Signal close
            except asyncio.QueueFull:
                pass
        self._subscribers.clear()

    async def _heartbeat_loop(self) -> None:
        while True:
            try:
                await asyncio.sleep(HEARTBEAT_INTERVAL_SECONDS)
                # Dispatch heartbeat sentinel — None means heartbeat to SSE layer
                for q in list(self._subscribers):
                    # Use special sentinel — we repurpose None or use a distinct marker
                    # For simplicity, heartbeat is handled at SSE layer by checking None
                    pass
                # Send heartbeat directly to SSE layer via a special event
                # The SSE layer sends ": heartbeat\n\n" on its own timer
            except asyncio.CancelledError:
                break
