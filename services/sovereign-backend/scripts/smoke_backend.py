#!/usr/bin/env python
"""
Backend smoke test — starts the backend subprocess and verifies behavior.
Uses only loopback traffic. No external network.
Does NOT commit or log the temporary token.
"""
from __future__ import annotations

import json
import os
import secrets
import signal
import subprocess
import sys
import time
import urllib.request
import urllib.error
import urllib.parse

PYTHON = sys.executable

checks_passed = []
checks_failed = []


def check(name: str, passed: bool, detail: str = "") -> None:
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] {name}" + (f": {detail}" if detail else ""))
    (checks_passed if passed else checks_failed).append(name)


def http_get(url: str, headers: dict | None = None, expect_status: int = 200):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            body = resp.read()
            status = resp.status
            resp_headers = dict(resp.headers)
            return status, body, resp_headers
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), dict(exc.headers)
    except Exception as exc:
        return -1, str(exc).encode(), {}


# --- Generate temporary in-memory token (not committed, not logged) ----------
token = secrets.token_hex(32)

# --- Start backend subprocess ------------------------------------------------
env = dict(os.environ)
env["SOVEREIGN_BACKEND_AUTH_TOKEN"] = token

proc = subprocess.Popen(
    [PYTHON, "-m", "sovereign_backend", "serve"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    env=env,
    text=True,
)

port = None
host = None
pid_from_desc = None
startup_desc = None

try:
    # Read the startup descriptor from stdout
    deadline = time.monotonic() + 15.0
    while time.monotonic() < deadline:
        line = proc.stdout.readline()
        if not line:
            time.sleep(0.05)
            continue
        line = line.strip()
        if line.startswith("SOVEREIGN_BACKEND_READY"):
            startup_desc = line
            json_part = line[len("SOVEREIGN_BACKEND_READY"):].strip()
            try:
                desc = json.loads(json_part)
                host = desc.get("host")
                port = desc.get("port")
                pid_from_desc = desc.get("pid")
                check("Ready descriptor received", True, f"port={port}")
                check("Startup protocol version", desc.get("startup_protocol_version") == "1.0")
                check("Descriptor host is loopback", host == "127.0.0.1", str(host))
                check("Descriptor port is valid", isinstance(port, int) and 1 <= port <= 65535, str(port))
                check("Descriptor has pid", isinstance(pid_from_desc, int))
                check("Token absent from descriptor", "token" not in json_part.lower())
                check("Auth absent from descriptor", "auth" not in json_part.lower())
            except json.JSONDecodeError as exc:
                check("Descriptor is valid JSON", False, str(exc))
            break

    if port is None:
        check("Ready descriptor received", False, "timeout waiting for SOVEREIGN_BACKEND_READY")
        sys.exit(1)

    base_url = f"http://{host}:{port}"
    time.sleep(0.3)  # brief wait for Uvicorn to start accepting

    # Retry liveness a few times to allow Uvicorn to be ready
    for _attempt in range(20):
        st, _b, _h = http_get(f"{base_url}/-/live", headers={"Host": f"127.0.0.1:{port}"})
        if st == 200:
            break
        time.sleep(0.5)

    # --- Liveness (public) ---------------------------------------------------
    status, body, headers = http_get(
        f"{base_url}/-/live",
        headers={"Host": f"127.0.0.1:{port}"},
    )
    check("Liveness returns 200", status == 200, str(status))
    try:
        live_body = json.loads(body)
        check("Liveness body is minimal", live_body == {"status": "alive"})
    except Exception:
        check("Liveness body is minimal", False)

    # --- Readiness without token → 401 ---------------------------------------
    status, body, headers = http_get(
        f"{base_url}/api/v1/health/ready",
        headers={"Host": f"127.0.0.1:{port}"},
    )
    check("Missing auth returns 401", status == 401, str(status))

    # --- Readiness with wrong token → 401 ------------------------------------
    wrong = secrets.token_hex(32)
    status, body, headers = http_get(
        f"{base_url}/api/v1/health/ready",
        headers={"Authorization": f"Bearer {wrong}"},
    )
    check("Wrong token returns 401", status == 401, str(status))

    # --- Readiness with correct token → 200 ----------------------------------
    status, body, headers = http_get(
        f"{base_url}/api/v1/health/ready",
        headers={"Authorization": f"Bearer {token}", "Host": f"127.0.0.1:{port}"},
    )
    check("Correct auth returns 200", status == 200, str(status))

    # --- Runtime metadata ----------------------------------------------------
    status, body, headers = http_get(
        f"{base_url}/api/v1/meta/runtime",
        headers={"Authorization": f"Bearer {token}", "Host": f"127.0.0.1:{port}"},
    )
    check("Metadata returns 200", status == 200, str(status))
    try:
        meta = json.loads(body)
        check("Metadata capabilities truthful", meta["capabilities"]["database"] == "not-configured")
        check("Token absent from metadata", token not in str(meta))
    except Exception as exc:
        check("Metadata parsing", False, str(exc))

    # --- Request-ID header ---------------------------------------------------
    status, body, rh = http_get(f"{base_url}/-/live", headers={"Host": f"127.0.0.1:{port}"})
    req_id_key = [k for k in rh if k.lower() == "x-request-id"]
    check("Request-ID header present", len(req_id_key) > 0)

    # --- CORS not permissive -------------------------------------------------
    status, body, rh = http_get(
        f"{base_url}/-/live",
        headers={"Origin": "http://example.com", "Host": f"127.0.0.1:{port}"},
    )
    cors = [k for k in rh if "access-control-allow-origin" in k.lower()]
    check("No permissive CORS header", len(cors) == 0)

    # --- Token absent from stdout/stderr ------------------------------------
    proc.stdout.flush()
    # We don't block-read all stdout, but the startup descriptor should be the only stdout line
    # The token must not appear in captured startup output
    check("Token absent from startup descriptor", token not in (startup_desc or ""))

finally:
    # --- Terminate cleanly ---------------------------------------------------
    try:
        if sys.platform == "win32":
            proc.terminate()
        else:
            proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=10)
        check("Process shut down cleanly", proc.returncode is not None)
    except Exception as exc:
        proc.kill()
        check("Process shut down cleanly", False, str(exc))

# Summary
print()
total = len(checks_passed) + len(checks_failed)
print(f"Smoke test: {len(checks_passed)}/{total} checks passed")
if checks_failed:
    print(f"FAILED: {checks_failed}", file=sys.stderr)
    sys.exit(1)
else:
    print("Smoke test passed.")
    sys.exit(0)
