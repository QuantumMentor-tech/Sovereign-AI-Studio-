"""Tests for event history and replay — Step 23."""
import asyncio
import pytest
from sovereign_backend.events.broker import EventBroker


@pytest.mark.asyncio
async def test_replay_order():
    broker = EventBroker()
    events = [broker.publish("job.created", job_id=f"j{i}", job_revision=i) for i in range(5)]
    replayed = broker.replay_since(events[1].event_id)
    ids = [e.event_id for e in replayed]
    assert ids == sorted(ids)
    await broker.stop()


@pytest.mark.asyncio
async def test_replay_empty_when_no_history():
    broker = EventBroker()
    assert broker.replay_since(0) == []
    await broker.stop()


@pytest.mark.asyncio
async def test_needs_reset_on_session_change():
    broker = EventBroker()
    assert broker.needs_reset(None, "wrong-session-id") is True
    assert broker.needs_reset(None, broker.session_id) is False
    await broker.stop()


@pytest.mark.asyncio
async def test_needs_reset_on_gap():
    broker = EventBroker()
    # Publish some events, then request an ID older than oldest retained
    from sovereign_backend.events.broker import MAX_EVENT_HISTORY
    for i in range(MAX_EVENT_HISTORY + 10):
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    # Oldest retained event should be > 1 after overflow
    events = list(broker._history)
    oldest_id = events[0].event_id
    assert oldest_id > 1
    # Client requesting ID before oldest should trigger reset
    assert broker.needs_reset(oldest_id - 1, broker.session_id) is True
    await broker.stop()
