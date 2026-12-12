"""
In-memory execution event broker for Step 49.
"""
from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from sovereign_backend.execution.models import utc_now_iso

MAX_EVENTS_PER_RUN = 256


@dataclass(frozen=True)
class ExecutionEvent:
    event_id: str
    execution_run_id: str
    event_type: str
    step_id: str | None
    state: str
    message: str
    payload: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now_iso)


class ExecutionEventBroker:
    def __init__(self) -> None:
        self._history: dict[str, deque[ExecutionEvent]] = {}
        self._subscribers: dict[str, list[asyncio.Queue[ExecutionEvent]]] = {}

    def publish(self, event: ExecutionEvent) -> None:
        buf = self._history.setdefault(event.execution_run_id, deque(maxlen=MAX_EVENTS_PER_RUN))
        buf.append(event)
        for q in list(self._subscribers.get(event.execution_run_id, [])):
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                pass

    def list_events(self, execution_run_id: str) -> list[ExecutionEvent]:
        return list(self._history.get(execution_run_id, ()))

    def subscribe(self, execution_run_id: str) -> asyncio.Queue[ExecutionEvent]:
        q: asyncio.Queue[ExecutionEvent] = asyncio.Queue(maxsize=128)
        self._subscribers.setdefault(execution_run_id, []).append(q)
        return q

    def unsubscribe(self, execution_run_id: str, q: asyncio.Queue[ExecutionEvent]) -> None:
        subs = self._subscribers.get(execution_run_id)
        if subs and q in subs:
            subs.remove(q)
