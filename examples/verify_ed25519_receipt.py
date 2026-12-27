"""Offline JCS Canonical JSON Ed25519 Receipt Verifier for TrueGuardHQ Responses.

Verifies any signed response (`ed25519_receipt` or `notary_receipt`) offline against
TrueGuardHQ's DNS TXT Ed25519 public key (`trueguardhq.com` -> `v=MCPv1; k=ed25519; p=...`).

Usage:
    pip install cryptography
    python examples/verify_ed25519_receipt.py path/to/response.json
"""

from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

TRUEGUARD_PUBLIC_KEY_B64 = "2R1kHGq8kd0kkzEn3W+ltNV7tP6EAfcgENbCoeLgPq4="


def canonical_json_bytes(obj: Any) -> bytes:
    """Serialize a JSON object using deterministic sorted keys and compact UTF-8 separators."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def verify_trueguard_response(full_response: dict[str, Any], public_key_b64: str = TRUEGUARD_PUBLIC_KEY_B64) -> bool:
    """Extract receipt block, recompute JCS SHA-256, and verify Ed25519 signature."""
    payload = dict(full_response)
    # Unwrap MCP JSON-RPC tools/call wrapper if present
    if "result" in payload and isinstance(payload["result"], dict):
        sc = payload["result"].get("structuredContent")
        if isinstance(sc, dict):
            payload = dict(sc)

    receipt = payload.pop("ed25519_receipt", None) or payload.pop("notary_receipt", None)
    if not isinstance(receipt, dict):
        raise ValueError("Response does not contain an 'ed25519_receipt' or 'notary_receipt' object.")

    canonical_bytes = canonical_json_bytes(payload)
    computed_sha256 = hashlib.sha256(canonical_bytes).hexdigest()
    if receipt.get("payload_sha256") and receipt["payload_sha256"] != computed_sha256:
        return False

    pub_key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_b64))
    sig_bytes = base64.b64decode(receipt["signature_b64"])
    try:
        pub_key.verify(sig_bytes, canonical_bytes)
        return True
    except InvalidSignature:
        return False


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python examples/verify_ed25519_receipt.py <response.json>")
        return 1

    raw = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok = verify_trueguard_response(raw)
    if ok:
        print("VERIFIED: Ed25519 signature and canonical SHA-256 match TrueGuardHQ public key.")
        return 0
    print("FAILED: Signature mismatch or payload was modified after signing.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
