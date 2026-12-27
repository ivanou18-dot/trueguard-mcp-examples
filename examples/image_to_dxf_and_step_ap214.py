"""Compile a PNG/JPEG/WebP cutout into AutoCAD R2010 mm .DXF, 1:1mm .SVG & ISO 10303-21 STEP AP214 .STEP.

Zero LLM calls on TrueGuardHQ ($0.05/call via X-API-Key or free $0.15 instant trial key).
Downloads the 24-hour HMAC-signed .dxf, .svg, and .step artifacts and prints manufacturing physics metrics.

Usage:
    pip install httpx
    export TRUEGUARD_API_KEY="tg_test_..."   # Optional: auto-mints a free $0.15 trial key if unset
    python examples/image_to_dxf_and_step_ap214.py [optional_cutout_image.png]
"""

from __future__ import annotations

import base64
import hashlib
import os
import sys
from pathlib import Path

import httpx

GATEWAY_BASE = "https://mcp.trueguardhq.com"

# Embedded 64x64 RGBA transparent rounded-square cutout PNG when run without an input file argument
SAMPLE_RGBA_CUTOUT_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAAoklEQVR42u3bgQkAIQgF0JTbf2VviAK96zlA6COQ4BdVtW6uXJcX"
    "AAAAAAAAAAAAgFvr2T0gIlofE1UVbTege/gTPeSXhz/RS359+N2e8g/D7/RmDQIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAAADreCZnDcsLZUcwaVJYKrvSWVOSYtkZUZsQkwt/hmwBAAAAAAAAAAAAAFfWCzZUKnvevmX8AAAAAElFTkSuQmCC"
)


def resolve_or_mint_api_key(client: httpx.Client) -> str:
    env_key = os.getenv("TRUEGUARD_API_KEY", "").strip()
    if env_key:
        return env_key

    print("TRUEGUARD_API_KEY not set — minting free $0.15 instant trial key (3 x $0.05 CAD calls)...")
    resp = client.post(f"{GATEWAY_BASE}/v1/credits/trial")
    if resp.status_code != 200:
        raise RuntimeError(
            f"Trial mint returned HTTP {resp.status_code}: {resp.text}. "
            "Set TRUEGUARD_API_KEY or grab a $5 Starter key at https://trueguardhq.com/#api-key"
        )
    data = resp.json()
    print(f"Minted trial key prefix {data['key_prefix']}... ({data['balance_cents']} cents credit)\n")
    return data["api_key"]


def main() -> int:
    if len(sys.argv) > 1:
        img_path = Path(sys.argv[1]).expanduser().resolve()
        image_b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        stem = img_path.stem
    else:
        image_b64 = SAMPLE_RGBA_CUTOUT_PNG_B64
        stem = "sample_pod_cutout"

    out_dir = Path("cad_outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    with httpx.Client(timeout=45.0) as client:
        api_key = resolve_or_mint_api_key(client)
        resp = client.post(
            f"{GATEWAY_BASE}/v1/cad/compile-raster",
            headers={
                "Content-Type": "application/json",
                "X-API-Key": api_key,
            },
            json={
                "image_base64": image_b64,
                "target_width_mm": 85.0,
                "toolpath_mode": "step_ap214_solid",
                "min_wall_mm": 0.46,
                "extrude_mm": 3.0,
                "kerf_offset_mm": 0.0,
            },
        )
        resp.raise_for_status()
        body = resp.json()

        bounds = body["outer_bounds_mm"]
        receipt = body["ed25519_receipt"]
        print("=== TrueGuardHQ Raster -> AutoCAD R2010 DXF, SVG & STEP AP214 ===")
        print(f"  Cut Ready          : {body['is_cut_ready']} (STEP Half-Edges Paired={body['step_half_edge_paired']})")
        print(f"  Outer Bounds (mm)  : {bounds['width_mm']} x {bounds['height_mm']} x {bounds['extrude_mm']} mm")
        print(f"  Min Wall Verified  : {body['min_wall_mm_verified']} mm | Pierce Count: {body['pierce_count']}")
        print(f"  Cut Perimeter      : {body['cut_perimeter_mm']} mm | Bulge Arcs: {body['bulge_arc_segment_count']}")
        print(f"  24h Expires (UTC)  : {body['expires_at_utc']}")
        print(f"  Ed25519 SHA-256    : {receipt['payload_sha256']}\n")

        for ext, url_key, sha_key in (
            ("dxf", "dxf_r2010_url", "dxf_sha256"),
            ("svg", "svg_mm_url", "svg_sha256"),
            ("step", "step_ap214_url", "step_sha256"),
        ):
            url = body.get(url_key)
            if not url:
                continue
            dl = client.get(url)
            dl.raise_for_status()
            actual_sha = hashlib.sha256(dl.content).hexdigest()
            assert actual_sha == body[sha_key], f"SHA-256 mismatch on .{ext} artifact!"
            dest = out_dir / f"{stem}.{ext}"
            dest.write_bytes(dl.content)
            print(f"  Saved {dest} ({len(dl.content):,} bytes, SHA-256 verified)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
