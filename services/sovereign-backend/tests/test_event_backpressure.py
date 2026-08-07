"""Tests for subscriber backpressure — Step 23."""
import asyncio
import pytest
from sovereign_backend.events.broker import EventBroker, MAX_SUBSCRIBER_QUEUE


@pytest.mark.asyncio
async def test_slow_subscriber_removed():
    broker = EventBroker()
    q = broker.subscribe()
    for i in range(MAX_SUBSCRIBER_QUEUE + 5):
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    # Slow subscriber should be removed
    assert q not in broker._subscribers
    await broker.stop()


@pytest.mark.asyncio
async def test_workers_not_blocked_by_slow_subscriber():
    """Publishing must not block even with a full subscriber queue."""
    broker = EventBroker()
    q = broker.subscribe()
    # Fill the queue
    for i in range(MAX_SUBSCRIBER_QUEUE):
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    # One more should not deadlock/raise
    broker.publish("job.created", job_id="jlast", job_revision=1)
    await broker.stop()


@pytest.mark.asyncio
async def test_multiple_subscribers_independent():
    broker = EventBroker()
    q1 = broker.subscribe()
    q2 = broker.subscribe()
    broker.publish("job.created", job_id="j1", job_revision=1)
    e1 = await asyncio.wait_for(q1.get(), timeout=1.0)
    e2 = await asyncio.wait_for(q2.get(), timeout=1.0)
    assert e1.event_id == e2.event_id
    broker.unsubscribe(q1)
    broker.unsubscribe(q2)
    await broker.stop()
