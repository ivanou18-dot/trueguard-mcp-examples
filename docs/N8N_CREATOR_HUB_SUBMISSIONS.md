# n8n 3.0+ Creator Hub Copy-Paste Submission Sheet (`https://creators.n8n.io/dashboard`)

Pre-validated submission copy for `creators.n8n.io`. Submit **Submission #1** first; once approved by the n8n template review team, submit **Submission #2**.

---

## Submission #1 (Submit First)

- **Workflow JSON File to Upload:** `workflows/n8n_shopify_etsy_pod_image_to_dxf_step.json`
- **SEO Title (`62` / `75` chars):**
  ```text
  Convert Product Cutouts to AutoCAD DXF, Laser SVG & STEP AP214
  ```
- **Categories:** `Engineering`, `E-Commerce / Manufacturing`
- **Summary (Short Blurb):**
  ```text
  Deterministically compile transparent PNG, JPEG, or WebP product cutouts into cut-ready AutoCAD R2010 mm DXF, 1:1mm Laser SVG, and ISO 10303-21 STEP AP214 3D solid binaries with medial-axis wall verification and Ed25519 cryptographic receipts.
  ```

### Full Structured Markdown Description (Copy & Paste into Creator Hub)

```markdown
### Who is this for?
This template is built for **Shopify and Etsy print-on-demand (POD) sellers**, **laser-cutting and CNC routing job shops**, **custom metal/acrylic sign & badge makers**, and **manufacturing engineers** who need deterministic, machine-cuttable CAD files from 2D product cutout images without manual Illustrator/AutoCAD tracing.

### What problem does this solve?
Standard AI image-to-SVG tracers and LLM scripts output open paths, self-intersecting bowties, pixel staircases, unscaled viewport units, or fragile micro-walls that jam CNC CAM post-processors and drop interior stencil islands on laser tables. Worse, general image tools cannot emit valid **ISO 10303-21 STEP AP214** 3D solid B-Rep geometry for Fusion, SolidWorks, Onshape, or instant sheet-metal quoting engines.

### What this workflow does
1. **Loads CAD Job Parameters (`Set CAD Job Parameters`):** Sets an out-of-the-box sample transparent RGBA cutout `image_url`, physical `target_width_mm` (`100` mm), `toolpath_mode` (`step_ap214_solid`), minimum pinch-wall thickness `min_wall_mm` (`0.8` mm), and Z-extrusion depth `extrude_mm` (`3.0` mm).
2. **Compiles Deterministic 2D & 3D CAD (`Compile Image to DXF & STEP (TrueGuardHQ)`):** Sends a single authenticated `POST` call (`$0.05`/file, zero LLM inference) to `https://mcp.trueguardhq.com/v1/cad/compile-raster` using an `X-Idempotency-Key` header so retries within 24 hours cost `$0.00`.
3. **Verifies Manufacturing Physics (`Check Cut-Ready Physics Receipt`):** Inspects the returned digital-twin metrics (`is_cut_ready === true`, verified medial-axis wall floor, pierce count, cut perimeter, and `Ed25519` signed receipt) before releasing files to production.
4. **Downloads Signed CAD Binaries in Parallel:** Fetches the 24-hour HMAC-signed **AutoCAD R2010 mm `.dxf`** (`dxf_binary`) and **ISO 10303-21 STEP AP214 `.step`** (`step_binary`) attachments in parallel—or routes geometry exceptions to **Format Geometry Review Summary**.

### Setup instructions
1. **Mint a Free `$0` Trial Key (No Card or Signup):** Visit `https://trueguardhq.com/#api-key` (or run `curl -X POST https://mcp.trueguardhq.com/v1/credits/trial`) to generate an instant `tg_test_...` trial key good for **3 full CAD compilations**.
2. **Create an n8n Header Auth Credential:** In n8n, open **Credentials -> New -> Header Auth**, set **Name** to `X-API-Key` and **Value** to your `tg_test_...` (or prepaid `tg_live_...`) key, and select it inside the **Compile Image to DXF & STEP (TrueGuardHQ)** node.
3. **Click "Execute workflow":** Inspect the physics metrics JSON and download both the `.dxf` and `.step` binaries directly from the two final HTTP Request nodes.

### How to customize for Shopify / Etsy / Laser & CNC
- **Shopify or Etsy POD Orders:** Replace the manual trigger with a **Shopify Trigger (`Order Created`)** or **Webhook** node. If customers upload raw background photos, insert an HTTP Request or Gemini image background-removal node ahead of **Set CAD Job Parameters** to isolate a crisp silhouette cutout.
- **Toolpath Modes (`toolpath_mode`):**
  - `dxf_cut`: Closed kerf-compensated AutoCAD R2010 bulge-arc cut profiles.
  - `stencil_bridged`: Automatically adds `1.6 mm` structural bridges so interior letter/logo islands have `0` dropouts on laser/plasma cutters.
  - `dxf_centerline`: Single-stroke open medial-axis paths for V-carve routing and rotary engraving.
  - `step_ap214_solid`: Watertight extruded 3D `STEP AP214` solid B-Rep (`extrude_mm`: `0.5`–`50` mm) plus companion `.dxf` and `1:1 mm` `.svg`.
- **Shop-Floor Delivery:** Connect **Google Drive**, **AWS S3**, **Dropbox**, or **Gmail / Slack** after the two binary download nodes to drop `.dxf` and `.step` attachments straight into your CAM queue.
```

---

## Submission #2 (Submit Once Submission #1 Is Approved)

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

### Full Structured Markdown Description (Copy & Paste into Creator Hub)

```markdown
### Who is this for?
This template is designed for **US importers**, **licensed customs brokers**, **3PL freight forwarders**, and **ERP / landed-cost automation teams** auditing multi-SKU commercial invoices ahead of US Customs (CBP) entry filing.

### What problem does this solve?
Two expensive compliance traps routinely break spreadsheet landed-cost calculators:
1. **The January 9, 2027 (`23:59:59 ET`) China Section 301 Tariff Cliff:** 178 product exclusions under Chapter 99 headings `9903.88.69` (164 industrial/medical items) and `9903.88.70` (14 solar manufacturing items) revert to `+7.5%` or `+25.0%` ad valorem duties the second an entry crosses the cliff timestamp.
2. **AD/CVD Informal Entry Type 11 Disqualification & FY2027 MPF Clamping:** Low-value shipments (`<= $2,500`) normally qualify for `$2.77` electronic Informal Entry Type 11 ABI Merchandise Processing Fees—unless an active Antidumping or Countervailing Duty (`A-` / `C-`) order covers any SKU on the invoice, which forces Formal Entry (`0.3464%` ad valorem clamped to `$34.58–$670.86` under `91 FR 48398` + cash-deposit bonding).

### What this workflow does
1. **Prepares Multi-Line Commercial Invoice Data (`Set Commercial Invoice Lines`):** Provides a ready-to-run 2-line China ocean shipment (`entry_date_et: "2027-01-12"`, `mode_of_transport: "ocean"`, HTSUS `8486.10.0000` and `7604.21.0000`).
2. **Screens Section 301, AD/CVD & FY2027 User Fees (`Screen Invoice Lines & AD/CVD Exposure (TrueGuardHQ)`):** Calls `POST https://mcp.trueguardhq.com/v1/customs/batch-screen` (`$0.05`/invoice for up to 20 lines) to compute line-level Section 301 reversion duties, Commerce ITA Federal Register to CBP ACE cash-deposit rates & publication lag days, `+0.125%` ocean Harbor Maintenance Fee (HMF), header-clamped FY2027 MPF, and an `Ed25519` cryptographic receipt.
3. **Routes High-Exposure Entries (`Check Formal Type 01 or Post-Cliff Duty Exposure`):** Branches automatically whenever Informal Entry Type 11 is disqualified (`type11_eligible === false`) or post-cliff Section 301 duties exceed `$0`.
4. **Builds Broker Escalation or Auto-Clearance Packets:** Outputs either a structured **Formal Entry Type 01 Broker Alert** (with exact disqualification codes, AD/CVD cash-deposit totals, and `Ed25519` SHA-256 audit hash) or a **Standard Clearance Summary**.

### Setup instructions
1. **Mint a Free `$0` Trial Key (No Card or Signup):** Go to `https://trueguardhq.com/#api-key` (or `POST https://mcp.trueguardhq.com/v1/credits/trial`) to mint an instant `tg_test_...` key (`$0.15` free credit = 3 multi-line batch invoice audits or 7 single-SKU checks).
2. **Create an n8n Header Auth Credential:** In n8n, create a **Header Auth** credential with **Name** `X-API-Key` and **Value** `tg_test_...`, then attach it to **Screen Invoice Lines & AD/CVD Exposure (TrueGuardHQ)**.
3. **Click "Execute workflow":** Compare pre-cliff (`2027-01-08`) vs. post-cliff (`2027-01-12`) landed duty totals in seconds.

### How to customize
- **Connect ERP / Purchase Orders:** Replace the manual trigger with **NetSuite**, **SAP**, **Shopify B2B**, **Google Sheets**, or an **Email / PDF Commercial Invoice Extractor** feeding `1..20` SKU lines per shipment.
- **USMCA / FTA Exemption Simulation:** Pass optional `spi_code` values (such as `"S"` for USMCA, `"KR"`, `"SG"`, or `"AU"`) on qualifying lines to zero out Formal Type 01 MPF under `19 CFR 24.23(c)(1)(v)`.
- **Slack / Broker Dispatch:** Attach **Slack**, **Microsoft Teams**, or **Gmail** to the **Build Formal Entry Type 01 Broker Alert** branch so your customs broker receives pre-entry AD/CVD case numbers and Section 301 cliff exposure before vessel arrival.
```
