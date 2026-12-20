# NegativeSpace Master Financial & Operations Model

**File:** [`NegativeSpace_Master_Financial_and_Operations_Model.xlsx`](NegativeSpace_Master_Financial_and_Operations_Model.xlsx)  
**Automation Code:** [`generate_model.py`](generate_model.py) | **Verification Script:** [`verify_model.py`](verify_model.py)  
**Health Check:** **0 Errors** (`#REF!`, `#VALUE!`, `#NAME?`, `#DIV/0!`) checked by `verify_model.py`.

---

## 1. Overview & Architecture

This workbook is the commercial and operational source of truth for **NegativeSpace**. Built strictly under classic Wall Street / corporate finance modeling standards, every total, subtotal, and cross-metric linkage uses **authentic dynamic uppercase Excel formulas** (`SUM`, `IF`, `ROUND`, `PRODUCT`). There are zero hardcoded computed values.

### Color-Coding Standards
- **Blue Text (`#0000FF`) & Soft Yellow Fill (`#FFF2CC`):** Hardcoded model drivers, pricing levers, and user-editable inputs.
- **Black Text (`#000000`):** Calculated formulas within the same sheet.
- **Green Text (`#008000`):** Cross-sheet reference links.
- **Classic Navy Fill (`#1B365D`) & White Bold Text:** Primary table and section headers.
- **Double Bottom Border:** Classic accounting underline for total rows.

---

## 2. Workbook Tabs & Methodology

### Tab 1: `Executive_Summary`
- **Executive KPI Cards:**
  - **Winter 2027 Tuition Target:** `AED 20,224` (due early Jan 2027 at University of Wollongong in Dubai).
  - **Jan 2027 Projected Ending Cash:** `AED 9,555` (Milestone Bridge balance after fully clearing tuition).
  - **Full Year Gross Revenue:** `AED 334,290` (~`$91,025`).
  - **Full Year Net Retained Profit (EBITDA):** `AED 264,949` (~`$72,144` at a 79.3% net margin).
  - **Exit ARR (Month 12 Annualized Run-Rate):** `AED 411,840` (~`$112,141`).
- **Milestone Clearance Scorecard:** Tracks 6 chronological operational checkpoints (M1 to M6) with dynamic `=IF(...)` status flags (`FULLY FUNDED`, `ON TRACK`, `SCALING`).
- **Strategic Summary:** Outlines the dual bootstrap + grant capital model.

### Tab 2: `Assumptions_and_Inputs`
- **Exchange Rates & Macro Pegs:**
  - USD/AED: `3.6725` (UAE Central Bank fixed peg).
  - AED/INR: `22.50` (Market benchmark Nov 2026).
  - USD/INR: `82.63` (implied dynamic formula `=B6*B7`).
  - Initial Working Capital: `AED 2,500` (Founder starting balance).
- **Commercial Pricing Matrix:**
  - *Free Diagnostic:* `AED 0` / `$0` (15-minute prompt boundary audit lead magnet).
  - *48-Hr Optimization Sprint:* `AED 2,500` / `₹45,000` / `$681` (One-time upfront cash cow).
  - *Starter Space SaaS:* `AED 365` / `₹8,000` / `$99/mo` (Up to 10k negative queries/mo).
  - *Growth Space SaaS:* `AED 1,100` / `₹24,000` / `$299/mo` (Up to 50k queries/mo + live webhooks).
  - *Agency Fleet License:* `AED 2,560` / `₹56,000` / `$697/mo` (5 client spaces included).
  - *Enterprise BYOC:* `AED 6,500` / `₹145,000` / `$1,770/mo` (Air-gapped on-premise cluster).
- **Direct COGS Levers:**
  - Gemini Flash Inference: `AED 0.00037` per 1k queries (`$0.0001` via sub-cent caching).
  - Cloud Run & DB Compute: `AED 15.00` / client / month (`$4.08` post-free tier).
  - Payment Gateway: `2.9%` + `AED 1.00` fixed transaction fee (Stripe / Razorpay).
- **Fixed Monthly OpEx (Survival Budget):**
  - Dev Tools / GitHub / Vercel: `AED 115.00/mo`.
  - Aashim UAE Commute & Essentials: `AED 600.00/mo` (Dubai Metro + phone).
  - Navin Hardware & Connectivity Fund: `AED 222.22/mo` (`₹5,000/mo` in Rajkot, Gujarat).
  - Total Monthly Fixed Overhead: `AED 937.22/mo` (`₹21,087/mo`).
- **Target Funnel Conversion Constants:**
  - Outbound to Discovery Call: `12.0%`
  - Discovery Call to Free Diagnostic: `60.0%`
  - Diagnostic to Paid Sprint: `35.0%`
  - Sprint to Monthly Retainer: `40.0%`

### Tab 3: `Cash_Bridge_and_Runway`
- **Timeline:** 7 months (Month 1 Nov 2026 to Month 7 May 2027).
- **Core Mission:** Ensure Aashim's UOWD Winter 2027 tuition (`AED 20,224`) is 100% paid without outside debt or Halal violations.
- **Inflows:** NegativeSpace Sprints + SaaS MRR + BUILDBOX fast-cash backup sprints (`AED 2,500` - `AED 5,000/mo` buffer).
- **Outflows:** Living, tools, payment processing, and the critical `AED 20,224` tuition payment in Month 3 (Jan 2027).
- **Solvency Result:** Jan 2027 Ending Cash retains a healthy positive buffer of **`AED 9,555`**, proving solvency even before factoring in any competition prize money.

### Tab 4: `Outreach_Funnel_Economics`
- **Integration with Andy's 50-Company Prospect Master List:**
  - Batch size: 50 target accounts (20 Calls, 15 Emails, 15 IG DMs).
  - Discovery Calls Booked: `6.0` (12.0%).
  - Free Diagnostics Completed: `3.6` (60.0%).
  - Paid Sprints Closed: `1.26` (35.0%) -> **`AED 3,150`** immediate upfront cash per batch.
  - Retainers Converted: `0.50` (40.0%) -> **`AED 6,653`** annualized contract value.
- **Unit Economics per Lead:**
  - Immediate upfront cash per lead contacted: `AED 63.00`.
  - 1-Year Lifetime Value (LTV) per lead contacted: `AED 196.06`.
  - Leads required to fully fund Jan 2027 tuition purely from sprints: `321 leads` (approx. 6.4 CRM cycles or ~128 calling days).

### Tab 5: `12_Month_Proforma`
- Full 12-month operating projection from Nov 2026 to Oct 2027.
- **Customer Ramp:** Sprints scale from 1/mo to 7/mo; Active retainers scale to 26 active subscribers by Month 12.
- **Gross Revenue:** Grows from `AED 5,000` (Month 1) to `AED 51,820` (Month 12). Full Year Gross: `AED 334,290`.
- **COGS & Margins:** Direct costs remain low (`AED 53,794` full year), delivering an outstanding **83.9% Gross Margin**.
- **Net Operating Income (EBITDA):** `AED 264,949` full year (**79.3% Net Margin**).

### Tab 6: `Dubai_Grant_Scenario`
- **Purse:** USD 150,000 (AED 550,875) from the Dubai Create AI Agents Championship.
- **Corporate Off-The-Top Reserve (20%):**
  - Legal & UAE Trade License (DED/DIFC AI Campus): `USD 12,000` / `AED 44,070`.
  - R&D & Dedicated Compute Cluster: `USD 18,000` / `AED 66,105`.
  - Net Distributable Founder Pool: `USD 120,000` / `AED 440,700` (`₹9,915,750`).
- **Five-Person Team Split with Reverse Vesting:**
  - *Aashim (30%):* `USD 36,000` / `AED 132,210` (~6.5 trimesters of tuition).
  - *Navin (25%):* `USD 30,000` / `₹2,478,938`.
  - *Andy (15%):* `USD 18,000` / `₹1,487,363`.
  - *Purvansh (15%):* `USD 18,000` / `₹1,487,363`.
  - *Archit (15%):* `USD 18,000` / `₹1,487,363`.
- **Milestone Tranche Release:**
  - Tranche 1 (30% - Jan 2027): Entity setup & mobilization.
  - Tranche 2 (30% - Apr 2027): Alpha engine & 5 paid client sprints.
  - Tranche 3 (25% - Jul 2027): Production beta & 20 monthly retainers.
  - Tranche 4 (15% - Oct 2027): Dubai AI Week final showcase & enterprise SLAs.

---

## 3. How to Update or Re-run the Model

Run these from the repo root. Both work on Mac, Windows and Linux and need [uv](https://docs.astral.sh/uv/).

```bash
# 1. Edit levers in generate_model.py, then rebuild the workbook (this overwrites edits made in Excel)
uv run --no-project --with openpyxl python financial_models/generate_model.py

# 2. Calculate every formula and report errors
uv run --no-project --with "formulas[excel]" python financial_models/verify_model.py
```

The rebuilt workbook has no saved results, so previews show empty cells until you open and save it in Excel.
