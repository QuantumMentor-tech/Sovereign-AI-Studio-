"""
Plugin payload checksum verification and publisher signature verification for Step 57.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any


class SignatureVerificationError(PermissionError):
    """Raised when payload checksums or signatures fail verification."""


def verify_payload_checksums(entries: dict[str, bytes]) -> dict[str, str]:
    try:
        declared = json.loads(entries["checksums.json"].decode("utf-8"))
    except Exception as exc:
        raise SignatureVerificationError("Invalid checksums.json.") from exc
    if not isinstance(declared, dict):
        raise SignatureVerificationError("checksums.json must be a JSON object.")

    verified: dict[str, str] = {}
    for rel_path, content in entries.items():
        if rel_path in {"checksums.json", "signature.json"}:
            continue
        actual = hashlib.sha256(content).hexdigest()
        expected = declared.get(rel_path)
        if expected != actual:
            raise SignatureVerificationError(f"Checksum mismatch for '{rel_path}'.")
        verified[rel_path] = actual
    return verified


def verify_plugin_signature(
    *,
    entries: dict[str, bytes],
    manifest: dict[str, Any],
    manifest_checksum: str,
    trusted_publisher_keys: dict[str, bytes],
) -> tuple[str, str]:
    """
    Returns (signature_state, key_fingerprint).
    """
    if "signature.json" not in entries:
        return "missing-signature", ""

    try:
        sig_doc = json.loads(entries["signature.json"].decode("utf-8"))
    except Exception:
        return "invalid-signature", ""

    publisher = str(manifest.get("publisher", ""))
    plugin_id = str(manifest.get("plugin_id", ""))
    version = str(manifest.get("implementation_version", ""))
    sig_hex = str(sig_doc.get("signature", ""))
    key_fp = str(sig_doc.get("key_fingerprint", ""))

    if not sig_hex or not publisher:
        return "invalid-signature", key_fp

    pub_key = trusted_publisher_keys.get(publisher)
    if pub_key is None:
        # Valid-looking structure from an untrusted publisher
        if len(sig_hex) == 64 and all(c in "0123456789abcdef" for c in sig_hex.lower()):
            return "untrusted-valid-signature", key_fp
        return "invalid-signature", key_fp

    signing_payload = f"{plugin_id}:{version}:{manifest_checksum}".encode("utf-8")
    expected_sig = hmac.new(pub_key, signing_payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_sig, sig_hex):
        return "invalid-signature", key_fp

    expected_fp = hashlib.sha256(pub_key).hexdigest()[:16]
    return "trusted-publisher-signature", expected_fp
