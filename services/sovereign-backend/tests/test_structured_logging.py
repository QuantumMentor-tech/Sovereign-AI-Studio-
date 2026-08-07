"""Structured logging tests — Step 24."""
import json
import logging
import io
import pytest
from sovereign_backend.observability.logging import _JsonFormatter


def make_record(msg: str, **extra) -> logging.LogRecord:
    record = logging.LogRecord(
        name="test", level=logging.INFO,
        pathname="", lineno=0, msg=msg,
        args=(), exc_info=None,
    )
    for k, v in extra.items():
        setattr(record, k, v)
    return record


def test_formatter_produces_valid_json():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("test event")
    line = fmt.format(record)
    parsed = json.loads(line)
    assert parsed["level"] == "INFO"
    assert parsed["event"] == "test event"
    assert parsed["service"] == "sovereign-backend"
    assert parsed["backend_version"] == "0.1.0"


def test_formatter_includes_request_id():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("", request_id="req-abc")
    parsed = json.loads(fmt.format(record))
    assert parsed["request_id"] == "req-abc"


def test_formatter_includes_correlation_id():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("", correlation_id="corr-xyz")
    parsed = json.loads(fmt.format(record))
    assert parsed["correlation_id"] == "corr-xyz"


def test_formatter_omits_none_extras():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("event")
    parsed = json.loads(fmt.format(record))
    # None extras should not appear
    assert "request_id" not in parsed
    assert "correlation_id" not in parsed


def test_formatter_no_pid_in_output():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("event")
    parsed = json.loads(fmt.format(record))
    assert "pid" not in parsed


def test_line_size_limit():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    big_msg = "x" * 40000
    record = make_record(big_msg)
    line = fmt.format(record)
    assert len(line.encode("utf-8")) <= 32 * 1024 + 256  # some headroom for truncation suffix


def test_forbidden_fields_absent():
    fmt = _JsonFormatter("sovereign-backend", "0.1.0")
    record = make_record("event")
    line = fmt.format(record)
    for bad in ("authorization", "password", "request_body", "response_body", "job_parameters"):
        assert bad not in line.lower()
