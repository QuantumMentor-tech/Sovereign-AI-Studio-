"""
SSE endpoint helper — Step 23.
Formats events as text/event-stream. Authenticated. Heartbeats.
Last-Event-ID replay. Stream-reset on session change.
No token in URL. No CORS. No public stream.
"""
from __future__ import annotations
import asyncio
import json
import logging
from typing import AsyncIterator

from sovereign_backend.events.models import (
    JobEventEnvelope, StreamResetPayload, BackendSessionId,
)
from sovereign_backend.events.broker import EventBroker, HEARTBEAT_INTERVAL_SECONDS

logger = logging.getLogger(__name__)

HEARTBEAT_LINE = ": heartbeat\n\n"
MAX_EVENT_DATA_BYTES = 64 * 1024  # 64 KiB per event

__all__ = ["sse_event_generator"]


def _format_sse(event: JobEventEnvelope) -> str:
    """Format a job event as an SSE record."""
    data = json.dumps(event.model_dump(), ensure_ascii=False, separators=(",", ":"))
    if len(data.encode("utf-8")) > MAX_EVENT_DATA_BYTES:
        logger.warning('{"event": "sse_event_too_large", "event_id": %d}', event.event_id)
        return ""
    return f"id: {event.event_id}\nevent: {event.event_type}\ndata: {data}\n\n"


def _format_reset_sse(reason: str, broker: EventBroker) -> str:
    """Format a stream.reset SSE record."""
    payload = StreamResetPayload(reason=reason).model_dump()
    reset_event = JobEventEnvelope(
        event_id=0,
        event_type="stream.reset",
        backend_session_id=broker.session_id,
        payload=payload,
    )
    data = json.dumps(reset_event.model_dump(), ensure_ascii=False, separators=(",", ":"))
    return f"event: stream.reset\ndata: {data}\n\n"


async def sse_event_generator(
    broker: EventBroker,
    last_event_id: int | None = None,
    client_session_id: str | None = None,
) -> AsyncIterator[str]:
    """
    Yield SSE records for an authenticated Electron-main stream.
    Handles heartbeats, replay, backpressure, and session-change resets.
    """
    # Check for session change or replay gap
    if broker.needs_reset(last_event_id, client_session_id):
        yield _format_reset_sse("session_changed", broker)
        # Electron main will reconcile via job list
        return

    # Replay missed events
    if last_event_id is not None:
        replayed = broker.replay_since(last_event_id)
        for event in replayed:
            line = _format_sse(event)
            if line:
                yield line

    # Subscribe for live events
    subscriber_q = broker.subscribe()
    heartbeat_counter = 0

    try:
        while True:
            try:
                event_or_sentinel = await asyncio.wait_for(
                    subscriber_q.get(), timeout=HEARTBEAT_INTERVAL_SECONDS
                )
            except asyncio.TimeoutError:
                # Send heartbeat
                yield HEARTBEAT_LINE
                continue

            if event_or_sentinel is None:
                # Stream reset (slow subscriber or shutdown)
                yield _format_reset_sse("backpressure", broker)
                return

            line = _format_sse(event_or_sentinel)
            if line:
                yield line

    except asyncio.CancelledError:
        pass
    finally:
        broker.unsubscribe(subscriber_q)
