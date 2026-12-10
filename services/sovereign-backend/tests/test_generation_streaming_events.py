"""Generation states, delta coalescing, retention, replay, and snapshot recovery tests — Step 36."""
from sovereign_backend.generation_streaming.broker import GenerationEventBroker
from sovereign_backend.generation_streaming.buffers import PrivateGenerationBuffer, PrivateRetentionStore
from sovereign_backend.generation_streaming.coalescing import DeltaCoalescer
from sovereign_backend.generation_streaming.events import sanitize_delta_text
from sovereign_backend.generation_streaming.models import can_transition
from sovereign_backend.generation_streaming.snapshots import GenerationSnapshotStore


def test_state_transitions():
    assert can_transition("queued", "preparing")
    assert can_transition("queued", "cancelled")
    assert can_transition("streaming", "cancelling")
    assert can_transition("cancelling", "cancelled")
    assert not can_transition("completed", "cancelled")


def test_delta_sanitization_and_coalescing():
    assert sanitize_delta_text("hi\x00\x07\nthere") == "hi\nthere"
    emitted: list[tuple[str, int]] = []
    coalescer = DeltaCoalescer(lambda t, off: emitted.append((t, off)), max_delay_ms=50)
    # First token emitted immediately
    coalescer.push("Hello", now_mono=1.0)
    # Subsequent tokens within 50ms coalesced
    coalescer.push(" ", now_mono=1.01)
    coalescer.push("world", now_mono=1.02)
    assert len(emitted) == 1
    assert emitted[0] == ("Hello", 0)
    coalescer.flush(now_mono=1.03)
    assert len(emitted) == 2
    assert emitted[1] == (" world", 5)


def test_private_retention_eviction_and_snapshot_gap_recovery():
    snaps = GenerationSnapshotStore()
    snaps.create(generation_run_id="run-1", session_id="sess-1")
    snaps.update("run-1", state="streaming", append_text="abc", latest_sequence=3)

    ret = PrivateRetentionStore()
    buf = PrivateGenerationBuffer(generation_run_id="run-1", max_events=2)
    ret._buffers["run-1"] = buf
    broker = GenerationEventBroker(snaps, ret)

    for i in range(1, 4):
        broker.publish(
            event_type="generation.delta",
            generation_run_id="run-1",
            session_id="sess-1",
            generation_sequence=i,
            payload={"text_delta": "x", "character_offset": i - 1, "generation_sequence": i},
        )

    # Oldest evicted -> replay since 0 detects gap and sends generation.snapshot
    q, replay = broker.subscribe(last_event_id=0)
    assert any(ev.event_type == "generation.snapshot" for ev in replay)
    broker.unsubscribe(q)

    # Different backend_session_id triggers stream-reset
    q2, reset_replay = broker.subscribe(expected_backend_session_id="old-session-id")
    assert len(reset_replay) == 1
    assert reset_replay[0].event_type == "generation.stream-reset"
    broker.unsubscribe(q2)
