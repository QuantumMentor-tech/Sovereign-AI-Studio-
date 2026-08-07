"""Tests for event replay — Step 23."""
import asyncio
import pytest
from sovereign_backend.events.broker import EventBroker


@pytest.mark.asyncio
async def test_replay_since_returns_correct_events():
    broker = EventBroker()
    e1 = broker.publish("job.created", job_id="j1", job_revision=1)
    e2 = broker.publish("job.state.changed", job_id="j1", job_revision=2)
    e3 = broker.publish("job.completed", job_id="j1", job_revision=3)
    replayed = broker.replay_since(e1.event_id)
    assert len(replayed) == 2
    assert replayed[0].event_id == e2.event_id
    await broker.stop()


@pytest.mark.asyncio
async def test_replay_none_returns_empty():
    broker = EventBroker()
    broker.publish("job.created", job_id="j1", job_revision=1)
    assert broker.replay_since(None) == []
    await broker.stop()


@pytest.mark.asyncio
async def test_replay_gap_signals_reset_needed():
    broker = EventBroker()
    # Simulate old ID not in history
    assert broker.needs_reset(0, broker.session_id) is False  # No events yet
    for i in range(1100):  # Overflow history
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    assert broker.needs_reset(1, broker.session_id) is True
    await broker.stop()
