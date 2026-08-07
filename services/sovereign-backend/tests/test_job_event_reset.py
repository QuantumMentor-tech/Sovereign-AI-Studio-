"""Tests for stream reset — Step 23."""
import asyncio
import pytest
from sovereign_backend.events.broker import EventBroker
from sovereign_backend.events.models import BackendSessionId


@pytest.mark.asyncio
async def test_session_change_signals_reset():
    broker = EventBroker()
    old_session = broker.session_id
    BackendSessionId.reset()  # Simulate backend restart
    broker2 = EventBroker()
    assert broker2.session_id != old_session
    assert broker2.needs_reset(None, old_session) is True
    await broker.stop()
    await broker2.stop()


@pytest.mark.asyncio
async def test_same_session_no_reset():
    broker = EventBroker()
    assert broker.needs_reset(None, broker.session_id) is False
    await broker.stop()
