# Tool Protocol Conformance Baseline

`services/sovereign-backend/tests/test_tools_step51.py` verifies:
- Protocol version compatibility & rejection of unknown major versions
- Tool identifier & manifest schema validation
- Checksum determinism & tamper detection
- Disabled tool rejection, unknown input rejection, invalid output rejection
- Timeout, pre-cancellation, and failure handling via test-only tools
- Terminal-state protection
