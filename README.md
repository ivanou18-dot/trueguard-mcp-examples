# TrueGuardHQ MCP & B2A Cryptographic Oracle Examples

Official MIT starter repository for **TrueGuardHQ** (`https://trueguardhq.com` / `https://mcp.trueguardhq.com`): stateless Streamable HTTP Model Context Protocol (`MCP`) servers and REST `/v1/*` APIs with deterministic **`Ed25519` signed receipts**.

---

## 1-Command Quickstart: Mint an Instant `$0.15` Free Trial Key (No Card or Signup)

Mint a live `tg_test_...` trial key (`15` cents = **3 to 15 paid calls** across all 6 MCP servers and 12 REST endpoints):

```bash
curl -sS -X POST https://mcp.trueguardhq.com/v1/credits/trial
```

Response:
```json
{
  "ok": true,
  "api_key": "tg_test_<your_32_hex_trial_key>",
  "balance_cents": 15,
  "calls_included": "3-15 paid calls ($0.01-$0.05/call)",
  "upgrade_url": "https://trueguardhq.com/#api-key"
}
```

Check your remaining balance anytime for free:
```bash
curl -sS https://mcp.trueguardhq.com/v1/credits/balance \
  -H "X-API-Key: $TRUEGUARD_API_KEY"
```

### Prepaid Production Top-Up & Machine Payment Rails
- **Card / Apple Pay (`$5.00` Starter or `$20.00` Production, non-expiring `tg_live_...`):**
  - Web Checkout: <https://trueguardhq.com/#api-key>
  - API Session Creator:
    ```bash
    curl -sS -X POST https://trueguardhq.com/v1/credits/checkout \
      -H "Content-Type: application/json" \
      -d '{"tier":"starter_5"}'
    ```
    (`"starter_5"` = `$5.00` / 100–500 calls; `"pro_20"` = `$20.00` / 400–2,000 calls. `X-Idempotency-Key` replays are `$0.00` for 24h; downstream `5xx` errors auto-refund.)
- **Autonomous Crypto Rails (`HTTP 402`):** Coinbase CDP `x402` v2 (`eip155:8453` Base Mainnet USDC) and Stripe `MPP` Tempo USDC.e.

---

## All 6 Stateless Streamable HTTP MCP Servers

Configure Cursor, Claude Desktop, or Windsurf using [`mcp_configs/mcp.json`](mcp_configs/mcp.json):

| Organ | MCP Endpoint | Free Scout Tool (`$0.00`) | Paid Tools (`$0.01–$0.05`) |
| --- | --- | --- | --- |
| **1. US Customs Section 301 & AD/CVD Notary (`v0.1.1`)** | `https://mcp.trueguardhq.com/mcp/customs` | `ping_customs_coverage`, `lookup_section301_exclusions_and_verify_receipt` | `verify_tariff_and_adcvd_transition` (`$0.02`), `batch_screen_entry_lines` (`$0.05`) |
| **2. AutoCAD R2010 DXF, STEP AP214 & Laser SVG Compiler (`v0.2.1`)** | `https://mcp.trueguardhq.com/mcp/cad` | `inspect_cad_constraints` | `certify_and_repair_cad` (`$0.03`), `generate_parametric_flat_pattern` (`$0.05`), `compile_raster_to_cnc_dxf` (`$0.05`) |
| **3. Quant Regime & Deflated Sharpe Oracle** | `https://mcp.trueguardhq.com/mcp/quant` | `ping_quant_engine` | `preflight_regime_toxicity` (`$0.02`), `audit_backtest_causality` (`$0.03`) |
| **4. FMCSA MOTUS Carrier & Bond Notary** | `https://mcp.trueguardhq.com/mcp/notary` | `ping_notary_status` | `verify_carrier_transition_risk` (`$0.01`), `batch_screen_counterparties` (`$0.05`) |
| **5. MCP Rug-Pull, Poisoning & Drift Probe** | `https://mcp.trueguardhq.com/mcp/probe` | `ping_probe_ledger` | `audit_mcp_or_a2a_integrity` (`$0.03`), `probe_endpoint_silent_failure` (`$0.04`) |
| **6. Headless ToneClone & SFZ Decompiler** | `https://mcp.trueguardhq.com/mcp/tone` | `grade_stem_harmonic_purity` | `decompile_stem_to_rig_and_sfz` (`$0.04`) |

---

## All 12 Stateless REST `/v1/*` JSON Endpoints

Every paid MCP tool is also exposed as a standard `POST` JSON endpoint accepting `X-API-Key: tg_live_...` / `tg_test_...` (or `Authorization: Bearer ...`):

1. `POST https://mcp.trueguardhq.com/v1/customs/verify-transition` (`$0.02`) — China Section 301 `9903.88.69`/`.70` Jan 9, 2027 cliff simulation, Commerce ITA-to-CBP ACE AD/CVD cash-deposit rate & lag days, and FY2027 Formal Type 01 vs. Informal Type 11 MPF/HMF calculation.
2. `POST https://mcp.trueguardhq.com/v1/customs/batch-screen` (`$0.05`) — Bulk screen `1..20` commercial invoice lines with header-clamped FY2027 MPF (`$34.58–$670.86`) and AD/CVD Type 11 disqualification.
3. `POST https://mcp.trueguardhq.com/v1/cad/compile-raster` (`$0.05`) — Zero-LLM PNG/JPEG/WebP cutout compiler emitting AutoCAD `R2010` mm `.DXF` (bulge arcs, `1.6mm` 0-dropout stencil bridges, or V-carve centerlines), `1:1mm` `.SVG`, and optional `ISO 10303-21 STEP AP214` solid B-Rep `.STEP` via 24-hour HMAC-signed download URLs (`GET /v1/artifacts/{id}?exp=...&sig=...`).
4. `POST https://mcp.trueguardhq.com/v1/cad/certify` (`$0.03`) — Snap micro-gaps & heal self-intersections into certified AutoCAD `R2010` mm `CUT_OUTLINE` DXF + SVG.
5. `POST https://mcp.trueguardhq.com/v1/cad/parametric` (`$0.05`) — Parametric CNC/laser flat-pattern generator (`mounting_bracket`, `flanged_plate`, `slotted_panel`).
6. `POST https://mcp.trueguardhq.com/v1/quant/preflight` (`$0.02`) — Adams-MacKay BOCD break probability, Wasserstein/KS drift, Hawkes branching ratio, and OU half-life.
7. `POST https://mcp.trueguardhq.com/v1/quant/audit-causality` (`$0.03`) — Skewness/kurtosis-adjusted PSR & Bailey-López de Prado Deflated Sharpe Ratio across `num_trials`.
8. `POST https://mcp.trueguardhq.com/v1/notary/verify-carrier` (`$0.01`) — Pre-joined USDOT/MC authority, BMC-84 bond 90-day flicker count, and chameleon shared-contact cluster flags.
9. `POST https://mcp.trueguardhq.com/v1/notary/batch-screen` (`$0.05`) — Bulk freight carrier risk screen (`1..25` USDOT/MC identifiers).
10. `POST https://mcp.trueguardhq.com/v1/probe/integrity` (`$0.03`) — Out-of-context remote MCP `tools/list` & A2A card audit for invisible Unicode steganography, prompt injection, and D1 rug-pull diffs.
11. `POST https://mcp.trueguardhq.com/v1/probe/canary` (`$0.04`) — Live canary check detecting `200 OK` silent-empty responses & soft error wrappers.
12. `POST https://mcp.trueguardhq.com/v1/tone/decompile` (`$0.04`) — In-memory 2048-sample Minimum-Phase IR WAV, 8th-order Chebyshev preamp weights, EQ bands, and `.sfz` instrument extraction.

---

## Included Examples & `n8n` Workflows

- [`workflows/n8n_shopify_pod_cad_drive_sheets_slack.json`](workflows/n8n_shopify_pod_cad_drive_sheets_slack.json) — **Flagship Multi-App `n8n` Creator Hub Template (19 functional nodes):** End-to-end Shopify `orders/paid` (plus 1-click sample POD order) -> Google Sheets `dedupe_key` replay guard -> TrueGuardHQ AutoCAD `R2010` mm `.DXF` & `ISO 10303-21 STEP AP214` 3D solid compiler (`Ed25519` physics gate + `continueErrorOutput` resilience) -> parallel Google Drive CAM folder uploads -> Google Sheets ledger update & Slack shop-floor / engineering hold alerts.
- [`examples/image_to_dxf_and_step_ap214.py`](examples/image_to_dxf_and_step_ap214.py) — Compiles a transparent cutout PNG into AutoCAD `R2010` mm `.DXF`, `1:1mm` `.SVG`, and `ISO 10303-21 STEP AP214` solid B-Rep `.STEP`, downloading and SHA-256-verifying the 24-hour signed artifacts.
- [`examples/customs_jan9_section301_cliff_check.py`](examples/customs_jan9_section301_cliff_check.py) — Mints (or reads) `TRUEGUARD_API_KEY` and screens China HTSUS lines across the **January 9, 2027 `23:59:59 ET`** Section 301 `9903.88.69`/`.70` cliff + FY2027 MPF/HMF rules.
- [`examples/verify_ed25519_receipt.py`](examples/verify_ed25519_receipt.py) — Offline JCS canonical JSON `Ed25519` receipt verifier against TrueGuardHQ's DNS TXT public key (`2R1kHGq8kd0kkzEn3W+ltNV7tP6EAfcgENbCoeLgPq4=`).
- [`workflows/n8n_shopify_etsy_pod_image_to_dxf_step.json`](workflows/n8n_shopify_etsy_pod_image_to_dxf_step.json) — Standalone `n8n` starter workflow compiling product cutout images into AutoCAD `R2010` mm `.DXF`, `1:1mm` `.SVG`, and `ISO 10303-21 STEP AP214` `.STEP` binaries with physics gating and parallel binary downloads.
- [`workflows/n8n_us_customs_jan9_section301_cliff_audit.json`](workflows/n8n_us_customs_jan9_section301_cliff_audit.json) — `n8n` Creator Hub workflow auditing multi-SKU commercial invoices across the Jan 9, 2027 China Section 301 tariff cliff, AD/CVD Formal Entry Type 01 disqualification, and FY2027 MPF/HMF rules.
- [`workflows/n8n_us_customs_301_tariff_screener.json`](workflows/n8n_us_customs_301_tariff_screener.json) — Minimal 2-node quick-start `n8n` workflow for batch commercial invoice screening.
- [`workflows/n8n_cad_dxf_manifold_repair.json`](workflows/n8n_cad_dxf_manifold_repair.json) — Minimal 2-node quick-start `n8n` workflow for automated laser/CNC DXF manifold healing.
- [`scripts/validate_trueguard_examples.py`](scripts/validate_trueguard_examples.py) — Automated UTF-8/no-BOM, secret-hygiene, sticky-note word-count, 2D canvas bounding-box collision, `/v1/cad/compile-raster` schema parity, and Node.js runtime validator.
- [`docs/N8N_CREATOR_HUB_SUBMISSIONS.md`](docs/N8N_CREATOR_HUB_SUBMISSIONS.md) — Ready-to-paste `creators.n8n.io` submission fields (`Title`, `Quick overview`, `How it works`, `Setup`, `Requirements`, `Customization`, `Additional info`).
- [`mcp_configs/mcp.json`](mcp_configs/mcp.json) — Ready-to-drop MCP configuration for Cursor, Claude Desktop, and Windsurf.

## Discovery & Support
- LLMs Catalog: <https://mcp.trueguardhq.com/llms.txt>
- OpenAPI 3.1 Spec: <https://mcp.trueguardhq.com/openapi.json>
- A2A Agent Card: <https://trueguardhq.com/.well-known/agent-card.json>
- Contact: `ops@trueguardhq.com`
