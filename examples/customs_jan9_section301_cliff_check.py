"""Screen China HTSUS entry lines before and after the Jan 9, 2027 Section 301 cliff + FY2027 MPF/HMF.

Usage:
    pip install httpx
    export TRUEGUARD_API_KEY="tg_test_..."   # Optional: script auto-mints a free trial key if unset
    python examples/customs_jan9_section301_cliff_check.py
"""

from __future__ import annotations

import json
import os
import sys
import httpx

GATEWAY_BASE = "https://mcp.trueguardhq.com"


def resolve_or_mint_api_key(client: httpx.Client) -> str:
    env_key = os.getenv("TRUEGUARD_API_KEY", "").strip()
    if env_key:
        return env_key

    print("TRUEGUARD_API_KEY not set — minting free $0.15 instant trial key...")
    resp = client.post(f"{GATEWAY_BASE}/v1/credits/trial")
    if resp.status_code != 200:
        raise RuntimeError(
            f"Trial mint returned HTTP {resp.status_code}: {resp.text}. "
            "Set TRUEGUARD_API_KEY or grab a $5 Starter key at https://trueguardhq.com/#api-key"
        )
    data = resp.json()
    key = data["api_key"]
    print(f"Minted trial key prefix {data['key_prefix']}... ({data['balance_cents']} cents credit)\n")
    return key


def main() -> int:
    with httpx.Client(timeout=20.0) as client:
        api_key = resolve_or_mint_api_key(client)
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": api_key,
        }

        for label, entry_date_et in (
            ("PRE-CLIFF ENTRY (Jan 8, 2027)", "2027-01-08"),
            ("POST-CLIFF ENTRY (Jan 12, 2027)", "2027-01-12"),
        ):
            resp = client.post(
                f"{GATEWAY_BASE}/v1/customs/verify-transition",
                headers=headers,
                json={
                    "htsus_code": "8486.10.0000",
                    "country_iso2": "CN",
                    "entered_value_usd": 1850.0,
                    "mode_of_transport": "ocean",
                    "entry_date_et": entry_date_et,
                },
            )
            resp.raise_for_status()
            body = resp.json()
            cliff = body["section301_cliff"]
            fees = body["entry_fees_fy2027"]
            receipt = body["ed25519_receipt"]

            print(f"=== {label} ===")
            print(f"  Chapter 99 Heading : {cliff['chapter99_heading']} ({cliff['us_note_ref']})")
            print(f"  Cliff State        : {cliff['cliff_state']} (expires {cliff['expires_at_et']})")
            print(f"  Applied 301 Rate   : {cliff['applied_301_rate_bps'] / 100:.2f}% (${cliff['estimated_301_duty_usd']:.2f})")
            print(f"  FY2027 MPF / HMF   : Type 11 Eligible={fees['type11_eligible']} | Applied MPF=${fees['applied_mpf_usd']:.2f} (Formal Type 01=${fees['formal_type01_mpf_usd']:.2f}) | Ocean HMF=${fees['hmf_usd']:.2f}")
            print(f"  Total Import Burden: ${body['estimated_total_import_burden_usd']:.2f}")
            print(f"  Ed25519 SHA-256    : {receipt['payload_sha256']}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
