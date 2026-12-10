"""
Generation SSE stream generator — Step 36.
15-second heartbeat, bounded subscriber queue, no-store cache headers.
"""
from __future__ import annotations
import asyncio
from typing import AsyncGenerator, Optional

from sovereign_backend.generation_streaming.broker import GenerationEventBroker
from sovereign_backend.generation_streaming.events import GenerationEventEnvelope

__all__ = ["HEARTBEAT_INTERVAL_SECONDS", "format_sse_event", "generation_sse_generator"]

HEARTBEAT_INTERVAL_SECONDS = 15.0


def format_sse_event(ev: GenerationEventEnvelope) -> str:
    return (
        f"id: {ev.event_id}\n"
        f"event: {ev.event_type}\n"
        f"data: {ev.model_dump_json()}\n\n"
    )


async def generation_sse_generator(
    broker: GenerationEventBroker,
    *,
    last_event_id: Optional[int] = None,
    expected_backend_session_id: Optional[str] = None,
) -> AsyncGenerator[str, None]:
    q, replay = broker.subscribe(
        last_event_id=last_event_id,
        expected_backend_session_id=expected_backend_session_id,
    )
    try:
        for ev in replay:
            yield format_sse_event(ev)

        while not broker.is_stopped():
            try:
                ev = await asyncio.wait_for(q.get(), timeout=HEARTBEAT_INTERVAL_SECONDS)
                yield format_sse_event(ev)
            except asyncio.TimeoutError:
                yield ": heartbeat\n\n"
    finally:
        broker.unsubscribe(q)
