"""Production hygiene, graph-integrity, sticky-note, and 2D canvas geometry validator.

Validates all workflows and examples in `trueguard-mcp-examples`, with strict n8n Creator Hub
multi-app, sticky-note, bounding-box, live `/v1/cad/compile-raster` schema, and Node.js Code
execution checks for `workflows/n8n_shopify_pod_cad_drive_sheets_slack.json`.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
FLAGSHIP_WF_REL = "workflows/n8n_shopify_pod_cad_drive_sheets_slack.json"
SUBMISSIONS_DOC_REL = "docs/N8N_CREATOR_HUB_SUBMISSIONS.md"

ALLOWED_EMAILS = {"ops@trueguardhq.com"}

SECRET_PATTERNS = [
    ("Live TrueGuard API Key", re.compile(r"\btg_live_[0-9a-fA-F]{16,}\b")),
    ("Trial TrueGuard API Key", re.compile(r"\btg_test_[0-9a-fA-F]{16,}\b")),
    ("Stripe Secret Key", re.compile(r"\bsk_(?:live|test)_[0-9a-zA-Z]{16,}\b")),
    ("Shopify Access Token", re.compile(r"\bshpat_[0-9a-fA-F]{16,}\b")),
    ("Slack Bot Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{16,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{32,}\b")),
    ("PEM Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PRIVATE )?KEY-----")),
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
NODE_REF_RE = re.compile(r"\$\(\s*['\"]([^'\"]+)['\"]\s*\)")

# Exact live POST https://mcp.trueguardhq.com/v1/cad/compile-raster response keys
# verified from b2a-forge/gateway/src/mcp_cad.ts, gateway/src/x402_gate.ts, and
# cloudrun_core/app/vendor_p2p/raster_cad_kernel.py (+ error fields on continueErrorOutput).
VERIFIED_COMPILE_RASTER_TOP_KEYS = {
    "schema_version",
    "toolpath_mode",
    "target_width_mm",
    "outer_bounds_mm",
    "width_mm",
    "height_mm",
    "min_wall_mm_requested",
    "min_wall_mm_verified",
    "kerf_offset_mm",
    "area_mm2",
    "cut_perimeter_mm",
    "pierce_count",
    "bridges_added_count",
    "remaining_dropout_islands",
    "bulge_arc_segment_count",
    "step_half_edge_paired",
    "is_cut_ready",
    "dxf_sha256",
    "svg_sha256",
    "step_sha256",
    "dxf_byte_size",
    "svg_byte_size",
    "step_byte_size",
    "quality_report",
    "dxf_r2010_url",
    "svg_mm_url",
    "step_ap214_url",
    "expires_at_utc",
    "dxf_base64",
    "svg_text",
    "step_base64",
    "inline_artifacts_omitted",
    "compute_ms",
    "ed25519_receipt",
    # Error-branch fields from HTTP 402 / 4xx / 5xx continueErrorOutput:
    "error",
    "message",
    "trial_exhausted",
    "api_key_error",
    "remaining_balance_cents",
    "card_api_key_topup_url",
    "card_api_key_topup_hint",
}

VERIFIED_RECEIPT_SUBKEYS = {
    "payload_sha256",
    "signature_hex",
    "signature_b64",
    "public_key_b64",
    "public_key_hex",
    "dns_txt_record",
    "signed_at_utc",
}

REQUIRED_FUNCTIONAL_NODES = {
    "On Shopify Order Paid": "n8n-nodes-base.shopifyTrigger",
    "Test With Sample POD Order": "n8n-nodes-base.manualTrigger",
    "Configure Workspace & CAD Defaults": "n8n-nodes-base.set",
    "Extract Custom POD Cutout Items": "n8n-nodes-base.code",
    "Lookup Job in Google Sheets Ledger": "n8n-nodes-base.googleSheets",
    "Filter Unprocessed Line Items": "n8n-nodes-base.if",
    "Skip Duplicate Webhook Replay": "n8n-nodes-base.noOp",
    "Compile Cutout to DXF & STEP": "n8n-nodes-base.httpRequest",
    "Verify Cut-Ready Physics & Receipt": "n8n-nodes-base.if",
    "Download Signed R2010 DXF": "n8n-nodes-base.httpRequest",
    "Upload DXF to Google Drive CAM Folder": "n8n-nodes-base.googleDrive",
    "Download Signed STEP AP214 Solid": "n8n-nodes-base.httpRequest",
    "Upload STEP or SVG to Google Drive": "n8n-nodes-base.googleDrive",
    "Combine Uploaded Drive Artifacts": "n8n-nodes-base.merge",
    "Record Cut-Ready Job in Google Sheets": "n8n-nodes-base.googleSheets",
    "Post Cut-Ready Ticket to Slack": "n8n-nodes-base.slack",
    "Format CAM Hold & Error Reason": "n8n-nodes-base.set",
    "Log Held Order in Google Sheets": "n8n-nodes-base.googleSheets",
    "Alert Engineering in Slack": "n8n-nodes-base.slack",
}

EXPECTED_SECTION_HEADINGS = {
    "## Ingest & normalize POD line items",
    "## Deduplicate against Sheets ledger",
    "## Compile CAD & verify cut physics",
    "## Archive CAD in Drive & notify shop",
    "## Route API or geometry holds",
}


def count_words(text: str) -> int:
    cleaned = re.sub(r"[`*_>#]+", " ", text)
    tokens = [tok for tok in re.split(r"\s+", cleaned.strip()) if tok]
    return len(tokens)


def iter_strings(obj: Any) -> list[str]:
    found: list[str] = []
    if isinstance(obj, str):
        found.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                found.append(k)
            found.extend(iter_strings(v))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(iter_strings(item))
    return found


def rects_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return not (ax1 <= bx0 or bx1 <= ax0 or ay1 <= by0 or by1 <= ay0)


def check_repo_hygiene() -> list[str]:
    report: list[str] = []
    tracked_files: list[Path] = []
    for p in sorted(REPO_ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(REPO_ROOT).parts
        if any(part.startswith(".git") or part == "__pycache__" for part in rel_parts):
            continue
        tracked_files.append(p)

    json_count = 0
    for p in tracked_files:
        raw = p.read_bytes()
        rel = p.relative_to(REPO_ROOT).as_posix()

        if raw.startswith(b"\xef\xbb\xbf"):
            raise AssertionError(f"{rel}: UTF-8 BOM detected (forbidden).")

        text = raw.decode("utf-8")
        for label, pat in SECRET_PATTERNS:
            m = pat.search(text)
            if m:
                raise AssertionError(f"{rel}: potential leaked secret ({label}) matched.")

        for email in EMAIL_RE.findall(text):
            if email.lower() not in ALLOWED_EMAILS:
                raise AssertionError(f"{rel}: disallowed email '{email}' found.")

        if p.suffix.lower() == ".json":
            json_count += 1
            parsed = json.loads(text)
            if rel.startswith("workflows/"):
                if "$env" in text:
                    raise AssertionError(f"{rel}: forbidden '$env' expression detected.")
                audit_basic_workflow_graph(rel, parsed)

    report.append(f"[PASS] Repo hygiene: {len(tracked_files)} tracked files, {json_count} UTF-8 (no-BOM) JSON files, 0 secrets, 0 '$env', 0 personal emails")
    return report


def audit_basic_workflow_graph(rel: str, wf: dict[str, Any]) -> None:
    nodes = wf.get("nodes")
    connections = wf.get("connections")
    assert isinstance(nodes, list) and len(nodes) > 0, f"{rel}: 'nodes' must be a non-empty list."
    assert isinstance(connections, dict), f"{rel}: 'connections' must be a dict."

    node_names = [n["name"] for n in nodes]
    assert len(node_names) == len(set(node_names)), f"{rel}: duplicate node names detected."
    node_set = set(node_names)

    for src_name, conn_obj in connections.items():
        assert src_name in node_set, f"{rel}: connection source '{src_name}' missing from nodes."
        for branch_type, branches in conn_obj.items():
            for branch in branches:
                for edge in branch:
                    tgt = edge.get("node")
                    assert tgt in node_set, (
                        f"{rel}: connection target '{tgt}' (from '{src_name}'/{branch_type}) missing from nodes."
                    )

    for s in iter_strings(wf):
        for ref_name in NODE_REF_RE.findall(s):
            assert ref_name in node_set, f"{rel}: expression reference $('{ref_name}') missing from nodes."


def validate_flagship_workflow() -> list[str]:
    report: list[str] = []
    wf_path = REPO_ROOT / FLAGSHIP_WF_REL
    assert wf_path.exists(), f"Missing flagship workflow: {FLAGSHIP_WF_REL}"

    raw = wf_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf"), "Flagship workflow contains UTF-8 BOM."
    try:
        raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise AssertionError(f"Flagship workflow contains non-ASCII byte at offset {exc.start} (use pure ASCII / ensure_ascii=True).") from exc

    wf = json.loads(raw.decode("utf-8"))
    expected_title = "Automate Shopify POD Laser & CNC Orders to Google Drive, Sheets and Slack"
    assert wf.get("name") == expected_title, f"Unexpected workflow name: {wf.get('name')}"
    assert wf.get("settings", {}).get("executionOrder") == "v1", "settings.executionOrder must be 'v1'."

    nodes: list[dict[str, Any]] = wf["nodes"]
    connections: dict[str, Any] = wf["connections"]

    stickies = [n for n in nodes if n["type"] == "n8n-nodes-base.stickyNote"]
    func_nodes = [n for n in nodes if n["type"] != "n8n-nodes-base.stickyNote"]
    func_by_name = {n["name"]: n for n in func_nodes}

    assert len(func_nodes) >= 15, f"Expected >= 15 functional nodes, got {len(func_nodes)}."
    for req_name, req_type in REQUIRED_FUNCTIONAL_NODES.items():
        assert req_name in func_by_name, f"Missing required functional node: '{req_name}'"
        actual_type = func_by_name[req_name]["type"]
        assert actual_type == req_type, f"Node '{req_name}' expected type '{req_type}', got '{actual_type}'"
        assert "\u2014" not in req_name, f"Node '{req_name}' contains em-dash."

    report.append(
        f"[PASS] Flagship functional nodes: {len(func_nodes)} functional nodes + {len(stickies)} sticky notes = {len(nodes)} total pure-ASCII nodes"
    )

    # --- Sticky Note Guidelines & Word Counts ---
    yellow_notes = [s for s in stickies if s["parameters"].get("color") == 4]
    white_notes = [s for s in stickies if s["parameters"].get("color") == 7]
    red_notes = [s for s in stickies if s["parameters"].get("color") == 3]
    other_notes = [s for s in stickies if s["parameters"].get("color") not in (3, 4, 7)]

    assert len(yellow_notes) == 1, f"Expected exactly 1 yellow (color=4) overview note, got {len(yellow_notes)}."
    assert len(white_notes) == 5, f"Expected exactly 5 white (color=7) section notes, got {len(white_notes)}."
    assert len(red_notes) == 1, f"Expected exactly 1 red (color=3) setup warning note, got {len(red_notes)}."
    assert len(other_notes) == 0, f"Disallowed sticky note colors found: {[s['parameters'].get('color') for s in other_notes]}"

    overview_text = yellow_notes[0]["parameters"]["content"]
    overview_words_ws = len(overview_text.split())
    overview_words_tok = count_words(overview_text)
    assert 160 <= overview_words_ws <= 260 and 160 <= overview_words_tok <= 260, (
        f"Yellow overview sticky word count must be 160..260 (ws={overview_words_ws}, tok={overview_words_tok})."
    )
    for line in overview_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            assert stripped in ("### How it works", "### Setup", "### Customization"), (
                f"Overview note contains disallowed heading '{stripped}' (only ### How it works / ### Setup / ### Customization allowed)."
            )
    for req_h in ("### How it works", "### Setup", "### Customization"):
        assert req_h in overview_text, f"Overview sticky missing '{req_h}'."

    # Verify overview sticky is top-left of canvas
    min_x = min(n["position"][0] for n in nodes)
    min_y = min(n["position"][1] for n in nodes)
    assert yellow_notes[0]["position"][0] == min_x and yellow_notes[0]["position"][1] == min_y, (
        f"Yellow overview sticky must sit at top-left ({min_x}, {min_y}), got {yellow_notes[0]['position']}."
    )

    found_section_headings: set[str] = set()
    section_word_counts: list[int] = []
    for ws in white_notes:
        content = ws["parameters"]["content"].strip()
        first_line = content.splitlines()[0].strip()
        found_section_headings.add(first_line)
        wc = count_words(content)
        section_word_counts.append(wc)
        assert wc < 42, f"Section sticky '{ws['name']}' must be < 42 words (< 45), got {wc}."
        for fn_name in func_by_name:
            assert fn_name not in content, (
                f"Section sticky '{ws['name']}' should explain section purpose without listing node name '{fn_name}'."
            )
    assert found_section_headings == EXPECTED_SECTION_HEADINGS, (
        f"Section headings mismatch: missing={EXPECTED_SECTION_HEADINGS - found_section_headings}, extra={found_section_headings - EXPECTED_SECTION_HEADINGS}"
    )

    red_text = red_notes[0]["parameters"]["content"]
    red_words = count_words(red_text)
    assert red_words < 32, f"Red warning sticky must be < 32 words (< 35), got {red_words}."
    for token in ("REPLACE_WITH_GOOGLE_SHEET_ID", "REPLACE_WITH_GOOGLE_DRIVE_FOLDER_ID", "#cnc-cam-queue"):
        assert token in red_text, f"Red warning sticky missing placeholder reminder '{token}'."

    cfg_x, cfg_y = func_by_name["Configure Workspace & CAD Defaults"]["position"]
    rx, ry = red_notes[0]["position"]
    rw = red_notes[0]["parameters"]["width"]
    rh = red_notes[0]["parameters"]["height"]
    assert rx <= cfg_x <= rx + rw and (ry + rh) < cfg_y, (
        "Red setup warning sticky must sit directly above Configure Workspace & CAD Defaults."
    )

    report.append(
        f"[PASS] Sticky-note audit: overview={overview_words_ws}w/{overview_words_tok}tok (color=4), 5 white sections={section_word_counts}w (<42w, color=7), red warning={red_words}w (<32w, color=3)"
    )

    # --- 2D Bounding-Box Collision, Enclosure & Column Spacing Audit ---
    sticky_boxes: list[tuple[str, tuple[float, float, float, float]]] = []
    for s in stickies:
        sx, sy = float(s["position"][0]), float(s["position"][1])
        sw = float(s["parameters"]["width"])
        sh = float(s["parameters"]["height"])
        sticky_boxes.append((s["name"], (sx, sy, sx + sw, sy + sh)))

    for i in range(len(sticky_boxes)):
        for j in range(i + 1, len(sticky_boxes)):
            n1, b1 = sticky_boxes[i]
            n2, b2 = sticky_boxes[j]
            assert not rects_overlap(b1, b2), f"Sticky bounding-box collision: '{n1}' {b1} overlaps '{n2}' {b2}."

    white_boxes = [
        (
            s["name"],
            (
                float(s["position"][0]),
                float(s["position"][1]),
                float(s["position"][0] + s["parameters"]["width"]),
                float(s["position"][1] + s["parameters"]["height"]),
            ),
        )
        for s in white_notes
    ]

    for fn in func_nodes:
        nx, ny = float(fn["position"][0]), float(fn["position"][1])
        enclosing = [
            sname
            for sname, (x0, y0, x1, y1) in white_boxes
            if (x0 + 60) <= nx <= (x1 - 160) and (y0 + 110) <= ny <= (y1 - 140)
        ]
        assert len(enclosing) == 1, (
            f"Functional node '{fn['name']}' at ({nx}, {ny}) is not cleanly enclosed with generous margins inside a white section sticky (matched={enclosing})."
        )

    min_dx = float("inf")
    for src_name, conn_obj in connections.items():
        sx_pos = float(func_by_name[src_name]["position"][0])
        for branches in conn_obj.values():
            for branch in branches:
                for edge in branch:
                    tx_pos = float(func_by_name[edge["node"]]["position"][0])
                    dx = tx_pos - sx_pos
                    min_dx = min(min_dx, dx)
                    assert dx >= 260, (
                        f"Horizontal spacing violation: '{src_name}' ({sx_pos}) -> '{edge['node']}' ({tx_pos}) is {dx}px (< 260px)."
                    )

    report.append(
        f"[PASS] Canvas 2D geometry: 0 sticky-on-sticky overlaps across {len(stickies)} stickies, 19/19 nodes enclosed with >=60px margins, min column spacing={int(min_dx)}px (>=260px)"
    )

    # --- Production Resilience & Live /v1/cad/compile-raster Schema Audit ---
    compile_node = func_by_name["Compile Cutout to DXF & STEP"]
    assert compile_node.get("retryOnFail") is True, "Compile node must set retryOnFail=True."
    assert compile_node.get("maxTries") == 2, "Compile node must set maxTries=2."
    assert compile_node.get("waitBetweenTries") == 2000, "Compile node must set waitBetweenTries=2000."
    assert compile_node.get("onError") == "continueErrorOutput", "Compile node must set onError='continueErrorOutput'."
    compile_branches = connections["Compile Cutout to DXF & STEP"]["main"]
    assert len(compile_branches) == 2, "Compile Cutout to DXF & STEP must have 2 outgoing main branches."
    assert compile_branches[0][0]["node"] == "Verify Cut-Ready Physics & Receipt"
    assert compile_branches[1][0]["node"] == "Format CAM Hold & Error Reason"

    verify_branches = connections["Verify Cut-Ready Physics & Receipt"]["main"]
    assert len(verify_branches) == 2
    assert {e["node"] for e in verify_branches[0]} == {
        "Download Signed R2010 DXF",
        "Download Signed STEP AP214 Solid",
    }
    assert verify_branches[1][0]["node"] == "Format CAM Hold & Error Reason"

    # Audit every $('Compile Cutout to DXF & STEP').item.json.<field> and direct downstream $json.<field>
    direct_compile_consumers = {
        "Verify Cut-Ready Physics & Receipt",
        "Download Signed R2010 DXF",
        "Download Signed STEP AP214 Solid",
        "Format CAM Hold & Error Reason",
    }
    compile_ref_re = re.compile(
        r"\$\(\s*['\"]Compile Cutout to DXF & STEP['\"]\s*\)\.(?:item|first\(\))\.json\.([A-Za-z0-9_]+)(?:\?\.)?(?:\.([A-Za-z0-9_]+))?"
    )
    direct_json_re = re.compile(r"\$json\.([A-Za-z0-9_]+)(?:\?\.([A-Za-z0-9_]+)|\.([A-Za-z0-9_]+))?")

    checked_fields: set[str] = set()
    for s in iter_strings(wf):
        for m in compile_ref_re.finditer(s):
            top_k, sub_k = m.group(1), m.group(2)
            assert top_k in VERIFIED_COMPILE_RASTER_TOP_KEYS, f"Unverified CAD response key: '{top_k}'"
            checked_fields.add(top_k)
            if top_k == "ed25519_receipt" and sub_k:
                assert sub_k in VERIFIED_RECEIPT_SUBKEYS, f"Unverified Ed25519 receipt key: '{sub_k}'"
                checked_fields.add(f"ed25519_receipt.{sub_k}")

    for cname in direct_compile_consumers:
        for s in iter_strings(func_by_name[cname]["parameters"]):
            for m in direct_json_re.finditer(s):
                top_k = m.group(1)
                sub_k = m.group(2) or m.group(3)
                assert top_k in VERIFIED_COMPILE_RASTER_TOP_KEYS, (
                    f"Node '{cname}' references unverified /v1/cad/compile-raster key '$json.{top_k}'"
                )
                checked_fields.add(top_k)
                if top_k == "ed25519_receipt" and sub_k:
                    assert sub_k in VERIFIED_RECEIPT_SUBKEYS, (
                        f"Node '{cname}' references unverified receipt key '$json.ed25519_receipt.{sub_k}'"
                    )
                    checked_fields.add(f"ed25519_receipt.{sub_k}")

    report.append(
        f"[PASS] /v1/cad/compile-raster schema parity & resilience: retryOnFail=True (maxTries=2, 2000ms), continueErrorOutput wired, verified keys={sorted(checked_fields)}"
    )

    # --- Execute JavaScript Code Node in Node.js (Foreground, stdin=DEVNULL) ---
    node_bin = shutil.which("node")
    assert node_bin is not None, "node executable required to test Extract Custom POD Cutout Items JS."
    js_code = func_by_name["Extract Custom POD Cutout Items"]["parameters"]["jsCode"]
    harness = f"""
const fn = new Function('$input', '$', {json.dumps(js_code)});
const samplePayload = {{
  id: 5891042001,
  name: '#POD-1042',
  financial_status: 'paid',
  line_items: [{{
    id: 1409281001,
    sku: 'SIGN-ACRYLIC-100MM',
    title: 'Custom Laser-Cut Acrylic Sign',
    quantity: 1,
    properties: [{{ name: 'cutout_image_url', value: 'https://trueguardhq.com/icon.png' }}, {{ name: 'target_width_mm', value: '100' }}]
  }}]
}};
const mockSelector = () => ({{ isExecuted: false }});

// Test 1: Manual sample fallback
const out1 = fn({{ all: () => [{{ json: {{ default_width_mm: 100, min_wall_mm: 0.8, extrude_mm: 3.0, kerf_offset_mm: 0.0, sample_order_payload: samplePayload }} }}] }}, mockSelector);
if (out1.length !== 1) throw new Error('Expected 1 sample item, got ' + out1.length);
if (out1[0].json.dedupe_key !== '5891042001_1409281001_SIGN-ACRYLIC-100MM') throw new Error('Bad dedupe_key: ' + out1[0].json.dedupe_key);
if (out1[0].json.toolpath_mode !== 'step_ap214_solid') throw new Error('Bad default mode: ' + out1[0].json.toolpath_mode);

// Test 2: Live multi-line Shopify order with SKU mode resolution + width clamping + non-CAD filtering
const liveOrder = {{
  id: 9001,
  name: '#POD-9001',
  default_width_mm: 100,
  min_wall_mm: 0.8,
  extrude_mm: 3.0,
  kerf_offset_mm: 0.0,
  line_items: [
    {{ id: 11, sku: 'STENCIL-MYLAR-250MM', properties: [{{ name: 'artwork_url', value: 'https://trueguardhq.com/icon.png' }}] }},
    {{ id: 12, sku: 'VCARVE-BRASS-2MM', properties: [{{ name: '_cutout_png', value: 'https://trueguardhq.com/icon.png' }}] }},
    {{ id: 13, sku: 'FLAT-2D-1500MM', properties: {{ cutout_image_url: 'https://trueguardhq.com/icon.png' }} }},
    {{ id: 14, sku: 'TSHIRT-COTTON-L', properties: [] }}
  ]
}};
const out2 = fn({{ all: () => [{{ json: liveOrder }}] }}, mockSelector);
if (out2.length !== 3) throw new Error('Expected 3 CAD items, got ' + out2.length);
if (out2[0].json.toolpath_mode !== 'stencil_bridged' || out2[0].json.target_width_mm !== 250) throw new Error('Stencil parse failed');
if (out2[1].json.toolpath_mode !== 'dxf_centerline' || out2[1].json.target_width_mm !== 5) throw new Error('Vcarve/min clamp failed');
if (out2[2].json.toolpath_mode !== 'dxf_cut' || out2[2].json.target_width_mm !== 992) throw new Error('2D/max clamp failed');

// Test 3: Order with zero custom CAD items -> clean []
const out3 = fn({{ all: () => [{{ json: {{ id: 9002, name: '#POD-9002', line_items: [{{ id: 99, sku: 'MUG-STD', properties: [] }}] }} }}] }}, mockSelector);
if (!Array.isArray(out3) || out3.length !== 0) throw new Error('Expected empty array for non-CAD order');
console.log('JS_CODE_OK');
"""
    proc = subprocess.run(
        [node_bin, "-e", harness],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0 or "JS_CODE_OK" not in proc.stdout:
        raise AssertionError(f"Extract Custom POD Cutout Items JS test failed: {proc.stderr or proc.stdout}")

    report.append("[PASS] JavaScript runtime audit: 'Extract Custom POD Cutout Items' executed cleanly across sample, multi-mode clamping, and empty-order test vectors")
    return report


def validate_submission_docs() -> list[str]:
    doc_path = REPO_ROOT / SUBMISSIONS_DOC_REL
    readme_path = REPO_ROOT / "README.md"
    assert doc_path.exists(), f"Missing {SUBMISSIONS_DOC_REL}"
    doc_text = doc_path.read_text(encoding="utf-8")
    readme_text = readme_path.read_text(encoding="utf-8")

    assert "n8n_shopify_pod_cad_drive_sheets_slack.json" in doc_text, "Submission doc missing flagship workflow filename."
    assert "n8n_shopify_pod_cad_drive_sheets_slack.json" in readme_text, "README.md missing flagship workflow filename."

    def extract_fenced_after(heading: str) -> str:
        pattern = re.compile(
            re.escape(heading) + r".*?```(?:text|markdown)?\s*\n(.*?)```",
            re.DOTALL,
        )
        m = pattern.search(doc_text)
        assert m is not None, f"Missing fenced copy-paste block after '{heading}' in {SUBMISSIONS_DOC_REL}"
        return m.group(1).strip()

    title_val = extract_fenced_after("### 1. Title")
    quick_val = extract_fenced_after("### 2. Quick overview")
    how_val = extract_fenced_after("### 3. How it works")
    setup_val = extract_fenced_after("### 4. Setup")
    req_val = extract_fenced_after("### 5. Requirements")
    cust_val = extract_fenced_after("### 6. Customization")
    add_val = extract_fenced_after("### 7. Additional info")

    assert len(title_val) <= 75, f"Title exceeds 75 chars ({len(title_val)})."
    quick_wc = len(quick_val.split())
    how_wc = len(how_val.split())
    setup_wc = len(setup_val.split())
    assert 35 <= quick_wc <= 48, f"Quick overview must be 35..48 words, got {quick_wc}."
    assert how_wc >= 80, f"How it works must be >= 80 words, got {how_wc}."
    assert setup_wc >= 50, f"Setup must be >= 50 words, got {setup_wc}."
    assert len(req_val.split()) >= 25
    assert len(cust_val.split()) >= 30
    assert len(add_val.split()) >= 30

    return [
        f"[PASS] Creator Hub submission copy & README: Title={len(title_val)} chars, Quick overview={quick_wc}w (35-48w), How it works={how_wc}w (80+w), Setup={setup_wc}w (50+w)"
    ]


def main() -> int:
    lines: list[str] = []
    lines.extend(check_repo_hygiene())
    lines.extend(validate_flagship_workflow())
    lines.extend(validate_submission_docs())
    print("=== TrueGuardHQ n8n Creator Hub & Examples Validation Report ===")
    for line in lines:
        print(" ", line)
    print("ALL VALIDATION GATES PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
