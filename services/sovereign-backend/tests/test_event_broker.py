"""Tests for the event broker — Step 23."""
import asyncio
import pytest
from sovereign_backend.events.broker import EventBroker


@pytest.mark.asyncio
async def test_broker_publishes_event():
    broker = EventBroker()
    q = broker.subscribe()
    broker.publish("job.created", job_id="j1", job_revision=1)
    event = await asyncio.wait_for(q.get(), timeout=1.0)
    assert event is not None
    assert event.event_type == "job.created"
    broker.unsubscribe(q)
    await broker.stop()


@pytest.mark.asyncio
async def test_broker_monotonic_ids():
    broker = EventBroker()
    e1 = broker.publish("job.created", job_id="j1", job_revision=1)
    e2 = broker.publish("job.state.changed", job_id="j1", job_revision=2)
    assert e2.event_id > e1.event_id
    await broker.stop()


@pytest.mark.asyncio
async def test_broker_history_bounded():
    from sovereign_backend.events.broker import MAX_EVENT_HISTORY
    broker = EventBroker()
    for i in range(MAX_EVENT_HISTORY + 10):
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    # History should not exceed max
    assert len(broker._history) <= MAX_EVENT_HISTORY
    await broker.stop()


@pytest.mark.asyncio
async def test_broker_replay_since():
    broker = EventBroker()
    e1 = broker.publish("job.created", job_id="j1", job_revision=1)
    e2 = broker.publish("job.state.changed", job_id="j1", job_revision=2)
    replayed = broker.replay_since(e1.event_id)
    assert len(replayed) == 1
    assert replayed[0].event_id == e2.event_id
    await broker.stop()


@pytest.mark.asyncio
async def test_broker_unsubscribe_cleanup():
    broker = EventBroker()
    q = broker.subscribe()
    broker.unsubscribe(q)
    assert q not in broker._subscribers
    await broker.stop()


@pytest.mark.asyncio
async def test_broker_slow_subscriber_closed():
    from sovereign_backend.events.broker import MAX_SUBSCRIBER_QUEUE
    broker = EventBroker()
    q = broker.subscribe()
    # Fill queue to max, then one more to trigger slow-subscriber handling
    for i in range(MAX_SUBSCRIBER_QUEUE + 1):
        broker.publish("job.created", job_id=f"j{i}", job_revision=1)
    # q should be removed from subscribers (slow subscriber closed)
    assert q not in broker._subscribers
    await broker.stop()
