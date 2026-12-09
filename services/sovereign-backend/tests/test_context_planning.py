"""Token estimation and deterministic context-window planning tests — Step 35."""
from sovereign_backend.sessions.context_planner import plan_context
from sovereign_backend.sessions.models import SessionMessageResponse
from sovereign_backend.sessions.token_estimation import estimate_tokens, estimate_tokens_heuristic


def _msg(msg_id: str, seq: int, role: str, content: str, tokens: int) -> SessionMessageResponse:
    return SessionMessageResponse(
        message_id=msg_id,
        session_id="sess-1",
        role=role,  # type: ignore[arg-type]
        content=content,
        sequence_number=seq,
        status="committed",
        generation_run_id=None,
        token_estimate=tokens,
        token_estimate_confidence="inferred",
        created_at="2026-12-09T00:00:00Z",
        updated_at="2026-12-09T00:00:00Z",
    )


def test_token_estimation_precedence_and_confidence():
    h = estimate_tokens_heuristic("abcdef")
    assert h.token_count == 2
    assert h.confidence == "inferred"

    verified = estimate_tokens("abcdef", runtime_tokenizer_fn=lambda _t: 3)
    assert verified.token_count == 3 and verified.confidence == "verified"

    reported = estimate_tokens("abcdef", adapter_estimate_fn=lambda _t: 4)
    assert reported.token_count == 4 and reported.confidence == "reported"


def test_context_planner_deterministic_and_excludes_older_messages():
    msgs = [
        _msg("m1", 1, "user", "First question", 200),
        _msg("m2", 2, "assistant", "First answer", 200),
        _msg("m3", 3, "user", "Latest question", 100),
    ]
    plan_a = plan_context(
        profile_context_size=512,
        model_context_length=1024,
        reserved_generation_tokens=128,
        system_instruction="Be concise.",
        instruction_template_content=None,
        messages=msgs,
        context_strategy="automatic-window",
    )
    plan_b = plan_context(
        profile_context_size=512,
        model_context_length=1024,
        reserved_generation_tokens=128,
        system_instruction="Be concise.",
        instruction_template_content=None,
        messages=msgs,
        context_strategy="automatic-window",
    )
    assert plan_a == plan_b
    assert plan_a.effective_context_limit == 512
    assert "m3" in plan_a.included_message_ids
    assert "m1" in plan_a.excluded_message_ids
    assert plan_a.truncation_required is True
    assert plan_a.estimation_confidence == "inferred"


def test_manual_selection_respects_latest_user_and_limits():
    msgs = [
        _msg("m1", 1, "user", "Old", 50),
        _msg("m2", 2, "assistant", "Old reply", 50),
        _msg("m3", 3, "user", "Newest", 50),
    ]
    plan = plan_context(
        profile_context_size=1024,
        model_context_length=1024,
        reserved_generation_tokens=128,
        system_instruction=None,
        instruction_template_content=None,
        messages=msgs,
        context_strategy="manual-selection",
        selected_message_ids=["m1"],
    )
    assert plan.included_message_ids == ["m1", "m3"]
    assert plan.excluded_message_ids == ["m2"]
