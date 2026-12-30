# n8n Creator Hub Copy-Paste Submission Sheet (`https://creators.n8n.io/dashboard`)

Pre-validated submission copy for `creators.n8n.io`. Submit the **Flagship Multi-App Submission (#1)** first; once approved by the n8n template review team, submit **Submission #2**.

---

## Flagship Submission #1 — Multi-App Shopify POD Laser & CNC CAM Pipeline (Submit First)

- **Workflow JSON File to Upload:** `workflows/n8n_shopify_pod_cad_drive_sheets_slack.json` (clean UTF-8 without BOM, pure ASCII, 19 functional nodes + 7 compliant sticky notes)
- **Suggested Categories:** `Engineering`, `E-Commerce / Manufacturing`, `Operations`

### 1. Title (`73` / `75` chars)

```text
Automate Shopify POD Laser & CNC Orders to Google Drive, Sheets and Slack
```

### 2. Quick overview (`44` words — target `35-48` words)

```text
Turn paid Shopify custom cutout orders into verified AutoCAD R2010 DXF and STEP AP214 3D CAD files with TrueGuardHQ, deduplicate webhook replays in Google Sheets, archive signed 2D and 3D manufacturing binaries to Google Drive, and post shop-floor tickets or geometry holds to Slack.
```

### 3. How it works (`214` words — target `80+` words)

```markdown
Built for Shopify and Etsy print-on-demand (POD) laser-cutting and CNC routing job shops, custom acrylic or sheet-metal sign makers, and manufacturing engineers, this workflow turns paid custom cutout orders into verified, cut-ready 2D and 3D CAD binaries without manual Illustrator or AutoCAD tracing.

1. **Ingest & Normalize POD Line Items:** Listens for live Shopify `orders/paid` webhooks (or runs immediately via **Test With Sample POD Order**), centralizes workspace IDs and CAD tolerances, isolates custom line items carrying a cutout image URL (`cutout_image_url`, `artwork_url`, or `_cutout_png`), resolves `toolpath_mode` from SKU tags, clamps millimeter width (`5..992 mm`), and creates a deterministic `dedupe_key`.
2. **Deduplicate Against Google Sheets:** Queries your `CAM_Jobs` ledger before calling the CAD compiler so duplicate Shopify webhook replays stop cleanly at `$0.00` cost.
3. **Compile CAD & Verify Cut Physics:** Calls `POST https://mcp.trueguardhq.com/v1/cad/compile-raster` (`$0.05`/file, zero LLM inference) with an `X-Idempotency-Key` header and automatic retry/error routing, then verifies `is_cut_ready === true`, signed artifact URLs, and the `Ed25519` cryptographic receipt.
4. **Archive to Drive & Notify Shop (or Hold):** Downloads and uploads the 24-hour signed AutoCAD R2010 `.dxf` and ISO 10303-21 `STEP AP214` `.step` (or `1:1 mm` `.svg`) files to Google Drive in parallel, updates Google Sheets, and posts shop-floor tickets—or routes HTTP 402 credit / sub-spec pinch-wall exceptions to an engineering hold alert in Slack.
```

### 4. Setup (`160` words — target `50+` words)

```markdown
1. **Create the Google Sheets Ledger:** Create a Google Sheet with a tab named `CAM_Jobs` and add these header columns in row 1: `dedupe_key`, `order_name`, `sku`, `status`, `toolpath_mode`, `min_wall_mm_verified`, `pierce_count`, `cut_perimeter_mm`, `dxf_drive_file_id`, `step_drive_file_id`, `receipt_signature`, and `hold_reason`.
2. **Mint a Free `$0` TrueGuardHQ Trial Key (No Card or Signup):** Open `https://trueguardhq.com/#api-key` (or run `curl -X POST https://mcp.trueguardhq.com/v1/credits/trial`) to generate an instant `tg_test_...` trial key good for **3 full CAD compilations**. In n8n, create a **Header Auth** credential with **Name** `X-API-Key` and **Value** `tg_test_...`, then select it on **Compile Cutout to DXF & STEP**.
3. **Connect App Credentials & Workspace IDs:** Connect your **Google Sheets OAuth2**, **Google Drive OAuth2**, **Slack Bot Token**, and **Shopify Access Token** credentials. Open **Configure Workspace & CAD Defaults** and replace `REPLACE_WITH_GOOGLE_SHEET_ID`, `REPLACE_WITH_GOOGLE_DRIVE_FOLDER_ID`, and `#cnc-cam-queue` with your real targets.
4. **Run a One-Click Dry Run:** Click **Test With Sample POD Order** to verify end-to-end compilation, Google Drive uploads, Sheets logging, and Slack alerts before activating live Shopify webhooks.
```

### 5. Requirements

```markdown
- **n8n** (`v1.60+`, Cloud or self-hosted)
- **TrueGuardHQ API Key** (`X-API-Key` Header Auth — free `$0` 3-file `tg_test_...` trial key with no card at `https://trueguardhq.com/#api-key`, or non-expiring `$5` / `$20` prepaid `tg_live_...` key)
- **Shopify Store Custom App Access Token** (`read_orders` scope for `orders/paid` webhooks; optional when testing with the embedded sample POD order)
- **Google Sheets OAuth2 Account** (with a `CAM_Jobs` ledger tab)
- **Google Drive OAuth2 Account** (with a target shop-floor CAM folder)
- **Slack Bot Token** (`chat:write` scope, invited to your `#cnc-cam-queue` channel)
```

### 6. Customization

```markdown
- **SKU-Driven Toolpath Modes (`toolpath_mode`):** Tag SKUs or pass a `toolpath_mode` line-item property to switch automatically across `step_ap214_solid` (watertight extruded 3D `STEP AP214` B-Rep + companion AutoCAD R2010 `.dxf`), `stencil_bridged` (adds `1.6 mm` structural holding bridges so interior letter/logo islands have `0` dropouts on laser/plasma tables), `dxf_cut` (closed 2D kerf-compensated bulge-arc cut profiles), or `dxf_centerline` (single-stroke medial-axis paths for V-carve routing and rotary engraving).
- **Raw Customer Photos:** If shoppers upload unsegmented phone photos rather than transparent RGBA cutouts, insert an HTTP Request background-removal node right ahead of **Compile Cutout to DXF & STEP**.
- **Alternative Storefronts:** Swap **On Shopify Order Paid** for an **Etsy**, **WooCommerce**, **Order Desk**, or **Webhook** trigger while keeping the Google Sheets deduplication ledger, CAD physics gate, Google Drive archiver, and Slack hold alerts intact.
```

### 7. Additional info

```markdown
- **Deterministic Zero-LLM Manufacturing Geometry:** TrueGuardHQ compiles AutoCAD R2010 (`$INSUNITS=4` mm) cardinal bulge-arc `LWPOLYLINE` entities and half-edge-paired ISO 10303-21 `STEP AP214` solids deterministically on CPU (`$0.05`/file; 24-hour `X-Idempotency-Key` retries cost `$0.00`; upstream `5xx` errors auto-refund).
- **24-Hour Signed URL Expiry:** Ephemeral signed `.dxf`, `.step`, and `.svg` download URLs expire automatically after 24 hours (`expires_at_utc`), which is why this workflow archives approved binaries directly into Google Drive.
- **Cryptographic Provenance:** Every compilation includes a canonical `Ed25519` receipt verifiable against `trueguardhq.com` DNS TXT (`v=MCPv1; k=ed25519; p=2R1kHGq8kd0kkzEn3W+ltNV7tP6EAfcgENbCoeLgPq4=`). Support: `ops@trueguardhq.com`.
```

---

## Submission #2 — US Customs Jan 9, 2027 Section 301 Cliff Audit (Submit Once #1 Is Approved)

- **Workflow JSON File to Upload:** `workflows/n8n_us_customs_jan9_section301_cliff_audit.json`
- **SEO Title (`66` / `75` chars):**
  ```text
  Audit US Customs Jan 9 2027 Section 301 Cliff, AD/CVD & FY2027 MPF
  ```
- **Categories:** `Finance & Accounting`, `Operations / Supply Chain`
- **Summary (Short Blurb):**
  ```text
  Screen multi-line commercial invoices against the January 9, 2027 China Section 301 tariff exclusion cliff (9903.88.69 / .70), Commerce-to-CBP AD/CVD cash-deposit rate lag, and FY2027 Formal Entry Type 01 vs. Informal Type 11 MPF rules.
  ```

### Full Structured Markdown Description

```markdown
### Who is this for?
This template is designed for **US importers**, **licensed customs brokers**, **3PL freight forwarders**, and **ERP / landed-cost automation teams** auditing multi-SKU commercial invoices ahead of US Customs (CBP) entry filing.

### What problem does this solve?
Two expensive compliance traps routinely break spreadsheet landed-cost calculators:
1. **The January 9, 2027 (`23:59:59 ET`) China Section 301 Tariff Cliff:** 178 product exclusions under Chapter 99 headings `9903.88.69` (164 industrial/medical items) and `9903.88.70` (14 solar manufacturing items) revert to `+7.5%` or `+25.0%` ad valorem duties the second an entry crosses the cliff timestamp.
2. **AD/CVD Informal Entry Type 11 Disqualification & FY2027 MPF Clamping:** Low-value shipments (`<= $2,500`) normally qualify for `$2.77` electronic Informal Entry Type 11 ABI Merchandise Processing Fees—unless an active Antidumping or Countervailing Duty (`A-` / `C-`) order covers any SKU on the invoice, which forces Formal Entry (`0.3464%` ad valorem clamped to `$34.58-$670.86` under `91 FR 48398` + cash-deposit bonding).

### Setup instructions
1. **Mint a Free `$0` Trial Key (No Card or Signup):** Go to `https://trueguardhq.com/#api-key` (or `POST https://mcp.trueguardhq.com/v1/credits/trial`) to mint an instant `tg_test_...` key (`$0.15` free credit = 3 multi-line batch invoice audits or 7 single-SKU checks).
2. **Create an n8n Header Auth Credential:** In n8n, create a **Header Auth** credential with **Name** `X-API-Key` and **Value** `tg_test_...`, then attach it to **Screen Invoice Lines & AD/CVD Exposure (TrueGuardHQ)**.
3. **Click "Execute workflow":** Compare pre-cliff (`2027-01-08`) vs. post-cliff (`2027-01-12`) landed duty totals in seconds.
```
