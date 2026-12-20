from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def build_negativespace_model():
    wb = openpyxl.Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # -------------------------------------------------------------------------
    # STYLES & PALETTE (Classic Navy / Corporate Financial Modeling Palette)
    # -------------------------------------------------------------------------
    font_name = "Segoe UI"
    
    # Fonts
    title_font = Font(name=font_name, size=16, bold=True, color="1B365D")
    subtitle_font = Font(name=font_name, size=10, italic=True, color="555555")
    section_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
    tbl_header_font = Font(name=font_name, size=10, bold=True, color="FFFFFF")
    tbl_subhdr_font = Font(name=font_name, size=10, bold=True, color="1B365D")
    
    bold_font = Font(name=font_name, size=10, bold=True, color="000000")
    bold_blue_font = Font(name=font_name, size=10, bold=True, color="0000FF")
    bold_green_font = Font(name=font_name, size=10, bold=True, color="008000")
    
    regular_font = Font(name=font_name, size=10, color="000000")
    input_font = Font(name=font_name, size=10, color="0000FF")          # Blue for hardcoded levers
    ref_font = Font(name=font_name, size=10, color="008000")            # Green for cross-sheet links
    footnote_font = Font(name=font_name, size=9, italic=True, color="777777")
    kpi_num_font = Font(name=font_name, size=16, bold=True, color="1B365D")
    kpi_label_font = Font(name=font_name, size=9, bold=True, color="555555")

    # Fills
    navy_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    dark_slate_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    subhdr_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    accent_ice_fill = PatternFill(start_color="E8EEF5", end_color="E8EEF5", fill_type="solid")
    input_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")    # Soft yellow for editable inputs
    zebra_fill = PatternFill(start_color="F9FBFD", end_color="F9FBFD", fill_type="solid")
    kpi_card_fill = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    success_fill = PatternFill(start_color="E2F0D9", end_color="E2F0D9", fill_type="solid")
    alert_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")

    # Borders
    thin_line = Side(border_style="thin", color="D9D9D9")
    dark_thin_line = Side(border_style="thin", color="1B365D")
    double_bottom_line = Side(border_style="double", color="000000")
    top_thin_line = Side(border_style="thin", color="000000")
    
    standard_border = Border(left=thin_line, right=thin_line, top=thin_line, bottom=thin_line)
    kpi_border = Border(left=dark_thin_line, right=dark_thin_line, top=dark_thin_line, bottom=dark_thin_line)
    header_border = Border(left=thin_line, right=thin_line, top=thin_line, bottom=dark_thin_line)
    total_border = Border(top=top_thin_line, bottom=double_bottom_line, left=thin_line, right=thin_line)

    # Alignments
    left_align = Alignment(horizontal="left", vertical="center")
    right_align = Alignment(horizontal="right", vertical="center")
    center_align = Alignment(horizontal="center", vertical="center")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Number Formats
    FMT_CURR_AED = '"AED" #,##0;("AED" #,##0);"-";@'
    FMT_CURR_USD = '"$"#,##0;("$"#,##0);"-";@'
    FMT_CURR_INR = '"₹"#,##0;("₹"#,##0);"-";@'
    FMT_DEC_AED = '"AED" #,##0.00;("AED" #,##0.00);"-";@'
    FMT_PERCENT = "0.0%"
    FMT_INT = "#,##0;(#,##0);\"-\";@"
    FMT_DEC = "#,##0.00;(#,##0.00);\"-\";@"

    # -------------------------------------------------------------------------
    # TAB 1: EXECUTIVE SUMMARY
    # -------------------------------------------------------------------------
    ws1 = wb.create_sheet(title="Executive_Summary")
    ws1.views.sheetView[0].showGridLines = True

    # Title Block
    ws1["A1"] = "NEGATIVESPACE — MASTER EXECUTIVE DASHBOARD"
    ws1["A1"].font = title_font
    ws1["A2"] = "Strategic Financial Runway, Milestone Scorecard & Commercial Execution Metrics (2026–2027)"
    ws1["A2"].font = subtitle_font

    # KPI Metric Cards (Rows 4-7)
    cards = [
        ("B4", "C4", "B5", "C5", "WINTER 2027 TUITION DUE", "='Assumptions_and_Inputs'!$B$41", FMT_CURR_AED, "Due: Early Jan 2027 (UOWD)"),
        ("E4", "F4", "E5", "F5", "JAN 2027 ENDING CASH", "='Cash_Bridge_and_Runway'!$D$25", FMT_CURR_AED, "Milestone Bridge Projected Balance"),
        ("H4", "I4", "H5", "I5", "FULL YEAR GROSS REVENUE", "='12_Month_Proforma'!$N$18", FMT_CURR_AED, "12-Month Proforma Operating Revenue"),
        ("K4", "L4", "K5", "L5", "FULL YEAR NET PROFIT", "='12_Month_Proforma'!$N$30", FMT_CURR_AED, "12-Month Retained Net Cash Flow"),
        ("N4", "O4", "N5", "O5", "MONTH 12 EXIT ARR", "=SUM('12_Month_Proforma'!$M$13:$M$16)*12", FMT_CURR_AED, "Annualized Recurring Run-Rate"),
    ]

    for top_l_lbl, top_r_lbl, val_l, val_r, title_txt, formula_val, num_fmt, note_txt in cards:
        ws1.merge_cells(f"{top_l_lbl}:{top_r_lbl}")
        top_cell = ws1[top_l_lbl]
        top_cell.value = title_txt
        top_cell.font = kpi_label_font
        top_cell.alignment = center_align
        top_cell.fill = kpi_card_fill

        ws1.merge_cells(f"{val_l}:{val_r}")
        val_cell = ws1[val_l]
        val_cell.value = formula_val
        val_cell.font = kpi_num_font
        val_cell.alignment = center_align
        val_cell.fill = kpi_card_fill
        val_cell.number_format = num_fmt

        # Subnote below card
        row_num = int(val_l[1]) + 1
        col_letter = val_l[0]
        note_cell = ws1[f"{col_letter}{row_num}"]
        note_cell.value = note_txt
        note_cell.font = footnote_font
        note_cell.alignment = center_align

        # Border around card
        for r in range(4, 6):
            for c in [top_l_lbl[0], top_r_lbl[0]]:
                ws1[f"{c}{r}"].border = kpi_border

    # Section 1: Strategic Tuition & Runway Scorecard (Row 9)
    ws1["A9"] = "1. STRATEGIC CASH MILESTONES & TUITION CLEARANCE SCORECARD"
    ws1["A9"].font = section_font
    ws1["A9"].fill = navy_fill
    ws1.merge_cells("A9:O9")

    headers_scorecard = [
        "Milestone Event", "Target Deadline", "Required Capital (AED)", 
        "Projected Cash Available", "Net Surplus / (Deficit)", "Execution Status", 
        "Contingency Action / Backstop", "Owner"
    ]

    ws1.row_dimensions[10].height = 25
    col_spans = [
        ("A10", "B10"), ("C10", "D10"), ("E10", "F10"), ("G10", "H10"),
        ("I10", "J10"), ("K10", "L10"), ("M10", "N10"), ("O10", "O10")
    ]
    for idx, (c1, c2) in enumerate(col_spans):
        if c1 != c2:
            ws1.merge_cells(f"{c1}:{c2}")
        cell = ws1[c1]
        cell.value = headers_scorecard[idx]
        cell.font = tbl_header_font
        cell.fill = dark_slate_fill
        cell.alignment = header_align
        cell.border = header_border

    # Data Rows for Scorecard
    scorecard_data = [
        ("M1: Launch & Diagnostic Outbound", "30-Nov-2026", 2500, "='Cash_Bridge_and_Runway'!$B$25", "=G11-E11", '=IF(I11>=0,"ON TRACK","AT RISK")', "50 Company Outbound Pipeline (Andy)", "Andy / Aashim"),
        ("M2: First 2 Paid Sprints Closed", "15-Dec-2026", 7500, "='Cash_Bridge_and_Runway'!$C$25", "=G12-E12", '=IF(I12>=0,"ON TRACK","AT RISK")', "Dubai SME Direct In-Person Demos", "Aashim"),
        ("M3: UOWD Winter Tuition Clearance", "05-Jan-2027", "='Assumptions_and_Inputs'!$B$41", "='Cash_Bridge_and_Runway'!$D$25", "=G13-E13", '=IF(I13>=0,"FULLY FUNDED","ACTION REQUIRED")', "BUILDBOX Fast-Cash Sprints Backup", "Aashim"),
        ("M4: Dubai AI Championship Final", "15-Jan-2027", 0, "='Cash_Bridge_and_Runway'!$E$25", "=G14-E14", '=IF(I14>=0,"PREPARING","DEFICIT")', "USD 150k Non-Dilutive Grant Pitch", "Aashim / Navin"),
        ("M5: 10 Active Monthly Retainers", "31-Mar-2027", 15000, "='Cash_Bridge_and_Runway'!$G$25", "=G15-E15", '=IF(I15>=0,"SCALING","AT RISK")', "Partner Integration / Agency Fleet", "Team"),
        ("M6: UOWD Autumn Tuition Reserve", "01-Sep-2027", "='Assumptions_and_Inputs'!$B$42", "='12_Month_Proforma'!$L$30", "=G16-E16", '=IF(I16>=0,"FULLY FUNDED","ACTION REQUIRED")', "Retained SaaS Net Operating Profit", "Aashim")
    ]

    for r_idx, row_vals in enumerate(scorecard_data, start=11):
        ws1.row_dimensions[r_idx].height = 20
        for c_idx, (c1, c2) in enumerate(col_spans):
            if c1 != c2:
                ws1.merge_cells(f"{c1}:{c2}")
            cell = ws1[c1]
            cell.value = row_vals[c_idx]
            cell.font = regular_font
            cell.border = standard_border
            
            # Alignments & Formats
            if c_idx in [0, 6, 7]:
                cell.alignment = left_align
            elif c_idx == 1:
                cell.alignment = center_align
            elif c_idx in [2, 3, 4]:
                cell.alignment = right_align
                cell.number_format = FMT_CURR_AED
                if str(row_vals[c_idx]).startswith("="):
                    cell.font = ref_font
                else:
                    cell.font = input_font
            elif c_idx == 5:
                cell.alignment = center_align
                cell.font = bold_font

    # Section 2: Core Business Model & Commercial Summary (Row 18)
    ws1["A18"] = "2. BUSINESS MODEL PILLARS & FINANCIAL ENGINE OVERVIEW"
    ws1["A18"].font = section_font
    ws1["A18"].fill = navy_fill
    ws1.merge_cells("A18:O18")

    ws1.merge_cells("A19:G23")
    ws1["A19"] = (
        "THE NEGATIVESPACE VALUE PROPOSITION:\n"
        "1. Core Problem: AI agents and enterprise RAG systems hallucinate, waste compute, and fail silently because "
        "they lack structural boundary maps of what they DO NOT know ('Negative Space').\n"
        "2. Monetization Hook: Free 15-minute diagnostic creates instant urgency by exposing prompt leakage and latent negative tokens.\n"
        "3. Cash-Cow Sprint: One-time AED 2,500 / ₹45,000 48-Hour Optimization Sprint delivers immediate high-margin upfront cash.\n"
        "4. Recurring Engine: Sprints convert at 40% into monthly monitoring retainers ($99–$699/mo), building sustainable compounding ARR."
    )
    ws1["A19"].font = regular_font
    ws1["A19"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws1["A19"].fill = accent_ice_fill
    ws1["A19"].border = standard_border

    ws1.merge_cells("I19:O23")
    ws1["I19"] = (
        "DUAL CAPITAL STRATEGY (BOOTSTRAP + GRANT UPSIDE):\n"
        "• Baseline Survival (Bootstrap Track): Requires zero outside funding. Fully funded by 2 client sprints/month + BUILDBOX fast-cash backup.\n"
        "  Guarantees 100% coverage of UOWD tuition (AED 20,224 due Jan 2027) while maintaining $0 zero-cost compute infrastructure.\n"
        "• Growth Multiplier (Dubai AI Championship): USD 150,000 non-dilutive grant applied for under UAE Youth Track.\n"
        "  Five-person team split: $18k–$36k each after reserves, under reverse vesting."
    )
    ws1["I19"].font = regular_font
    ws1["I19"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws1["I19"].fill = accent_ice_fill
    ws1["I19"].border = standard_border

    # -------------------------------------------------------------------------
    # TAB 2: ASSUMPTIONS & INPUTS
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet(title="Assumptions_and_Inputs")
    ws2.views.sheetView[0].showGridLines = True

    ws2["A1"] = "NEGATIVESPACE — MASTER REVENUE, COST & OPERATIONAL ASSUMPTIONS"
    ws2["A1"].font = title_font
    ws2["A2"] = "Dynamic Input Drivers, Pricing Tiers, Currency Benchmarks & Conversion Constants"
    ws2["A2"].font = subtitle_font

    # Section 1: Currencies & FX Pegs
    ws2["A4"] = "1. CURRENCY CONVERSION & MACRO BENCHMARKS"
    ws2["A4"].font = section_font
    ws2["A4"].fill = navy_fill
    ws2.merge_cells("A4:F4")

    fx_headers = ["Parameter", "Value / Rate", "Units", "Source / Methodology", "Notes"]
    for i, h in enumerate(fx_headers, start=1):
        c = ws2.cell(row=5, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    fx_rows = [
        ("USD to AED Exchange Rate", 3.6725, "AED per USD", "Central Bank of UAE Fixed Peg", "Official peg: 1 USD = 3.6725 AED"),
        ("AED to INR Exchange Rate", 22.50, "INR per AED", "Market Benchmark (Nov 2026)", "Working conversion: 1 AED = 22.50 INR"),
        ("USD to INR Implied Rate", "=B6*B7", "INR per USD", "Calculated Peg", "1 USD = ~82.63 INR implied"),
        ("Working Capital Starting Balance", 2500, "AED", "Founder Bootstrapping Capital", "Immediate available bank balance")
    ]

    for idx, (param, val, unit, src, notes) in enumerate(fx_rows, start=6):
        ws2.cell(row=idx, column=1, value=param).font = regular_font
        c_val = ws2.cell(row=idx, column=2, value=val)
        c_val.alignment = right_align
        if str(val).startswith("="):
            c_val.font = bold_font
            c_val.number_format = FMT_DEC
        else:
            c_val.font = input_font
            c_val.fill = input_fill
            c_val.number_format = FMT_DEC if idx != 9 else FMT_CURR_AED
        ws2.cell(row=idx, column=3, value=unit).font = regular_font
        ws2.cell(row=idx, column=4, value=src).font = regular_font
        ws2.cell(row=idx, column=5, value=notes).font = footnote_font
        for c in range(1, 6):
            ws2.cell(row=idx, column=c).border = standard_border

    # Section 2: Pricing Tiers & Unit Economics
    ws2["A11"] = "2. COMMERCIAL PRICING TIERS & UNIT REVENUE"
    ws2["A11"].font = section_font
    ws2["A11"].fill = navy_fill
    ws2.merge_cells("A11:G11")

    pricing_headers = ["Offering / Product Tier", "Price (AED)", "Price (INR)", "Price (USD)", "Billing Type", "Target Audience", "Monthly Volume Quota"]
    for i, h in enumerate(pricing_headers, start=1):
        c = ws2.cell(row=12, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    pricing_data = [
        ("Free Negative Space Diagnostic", 0, 0, "=B13/$B$6", "Free Lead Magnet", "Early Stage AI Startups / Agencies", "15-Min Audit / 1 Repository Scan"),
        ("48-Hr Optimization Sprint", 2500, 45000, "=B14/$B$6", "One-Time Upfront", "AI Founders, Production RAG Startups", "Full prompt & negative space mapping"),
        ("Starter Space SaaS Retainer", 365, 8000, "=B15/$B$6", "Monthly Recurring", "Solo Developers / Seed Stage Teams", "Up to 10k negative queries / month"),
        ("Growth Space SaaS Retainer", 1100, 24000, "=B16/$B$6", "Monthly Recurring", "Funded Startups / Active Agent Fleets", "Up to 50k queries / mo + live webhook sync"),
        ("Agency Fleet Management License", 2560, 56000, "=B17/$B$6", "Monthly Recurring", "Software Dev Agencies / Consultancies", "Up to 5 client tenant spaces included"),
        ("Enterprise BYOC / Custom Cluster", 6500, 145000, "=B18/$B$6", "Monthly Recurring", "FinTech, HealthTech, Enterprise Dubai", "Dedicated VPC / Air-gapped on-prem")
    ]

    for idx, row in enumerate(pricing_data, start=13):
        ws2.cell(row=idx, column=1, value=row[0]).font = regular_font
        
        # AED Price
        c_aed = ws2.cell(row=idx, column=2, value=row[1])
        c_aed.font = input_font
        c_aed.fill = input_fill
        c_aed.alignment = right_align
        c_aed.number_format = FMT_CURR_AED
        
        # INR Price
        c_inr = ws2.cell(row=idx, column=3, value=row[2])
        c_inr.font = input_font
        c_inr.fill = input_fill
        c_inr.alignment = right_align
        c_inr.number_format = FMT_CURR_INR
        
        # USD Price (Formula)
        c_usd = ws2.cell(row=idx, column=4, value=row[3])
        c_usd.font = bold_font
        c_usd.alignment = right_align
        c_usd.number_format = FMT_CURR_USD
        
        ws2.cell(row=idx, column=5, value=row[4]).font = regular_font
        ws2.cell(row=idx, column=6, value=row[5]).font = regular_font
        ws2.cell(row=idx, column=7, value=row[6]).font = footnote_font
        for c in range(1, 8):
            ws2.cell(row=idx, column=c).border = standard_border

    # Section 3: Cost of Goods Sold (COGS) & API Infrastructure
    ws2["A20"] = "3. DIRECT COST OF GOODS SOLD (COGS) & INFRASTRUCTURE LEVERS"
    ws2["A20"].font = section_font
    ws2["A20"].fill = navy_fill
    ws2.merge_cells("A20:F20")

    cogs_headers = ["Cost Component", "Unit Cost", "Unit", "Benchmark Tier", "Scaling Mechanism"]
    for i, h in enumerate(cogs_headers, start=1):
        c = ws2.cell(row=21, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    cogs_data = [
        ("Gemini 1.5/2.0 Flash Token Inference", 0.00037, "AED per 1k Queries", "$0.0001 / 1k req (Free Tier initially)", "Sub-cent token caching on Google Cloud"),
        ("Cloud Run & Storage Compute", 15.00, "AED / active client / mo", "Google Cloud Free Tier + Boost", "Scales smoothly at $4/mo per active client"),
        ("Payment Gateway Fee (Stripe/Razorpay %)", 0.029, "% of Gross Transaction", "2.9% Standard Processing", "Deducted automatically per checkout"),
        ("Payment Gateway Fixed Txn Fee", 1.00, "AED per transaction", "Fixed per transaction fee", "Standard credit card handling fee")
    ]

    for idx, (item, cost, unit, bm, scale) in enumerate(cogs_data, start=22):
        ws2.cell(row=idx, column=1, value=item).font = regular_font
        c_cost = ws2.cell(row=idx, column=2, value=cost)
        c_cost.font = input_font
        c_cost.fill = input_fill
        c_cost.alignment = right_align
        c_cost.number_format = FMT_PERCENT if idx == 24 else (FMT_DEC_AED if idx in [22, 25] else FMT_CURR_AED)
        ws2.cell(row=idx, column=3, value=unit).font = regular_font
        ws2.cell(row=idx, column=4, value=bm).font = regular_font
        ws2.cell(row=idx, column=5, value=scale).font = footnote_font
        for c in range(1, 6):
            ws2.cell(row=idx, column=c).border = standard_border

    # Section 4: Operational Expenses & Fixed Overhead
    ws2["A27"] = "4. MONTHLY FIXED OVERHEAD & FOUNDER SUSTENANCE"
    ws2["A27"].font = section_font
    ws2["A27"].fill = navy_fill
    ws2.merge_cells("A27:F27")

    opex_headers = ["Expense Item", "Monthly Amount (AED)", "Currency Equivalent", "Allocation / Purpose", "Criticality"]
    for i, h in enumerate(opex_headers, start=1):
        c = ws2.cell(row=28, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    opex_data = [
        ("Developer Tools & GitHub Copilot/Pro", 75.00, "=B29*$B$6", "Version control, agent sandboxes", "Essential"),
        ("Domain, SSL & Vercel Pro Hosting", 40.00, "=B30*$B$6", "negativespace.ai / web endpoint", "Essential"),
        ("Aashim UAE Local Commute & Living (Dubai)", 600.00, "=B31*$B$6", "Dubai Metro card, phone, daily essentials", "Non-negotiable"),
        ("Navin Hardware & Tech Grant (Gujarat)", 222.22, "=B32*$B$7", "₹5,000/mo high-speed fiber & tech stipend", "Critical team support"),
        ("Total Baseline Monthly Fixed OpEx", "=SUM(B29:B32)", "=SUM(C29:C32)", "Minimum burn required to operate", "Total Survival Budget")
    ]

    for idx, (item, aed_val, equiv_val, purp, crit) in enumerate(opex_data, start=29):
        is_total = (idx == 33)
        ws2.cell(row=idx, column=1, value=item).font = bold_font if is_total else regular_font
        
        c_aed = ws2.cell(row=idx, column=2, value=aed_val)
        c_aed.alignment = right_align
        c_aed.number_format = FMT_CURR_AED
        if str(aed_val).startswith("="):
            c_aed.font = bold_font
        else:
            c_aed.font = input_font
            c_aed.fill = input_fill
            
        c_eq = ws2.cell(row=idx, column=3, value=equiv_val)
        c_eq.alignment = right_align
        c_eq.font = bold_font if is_total else regular_font
        c_eq.number_format = FMT_CURR_INR
        
        ws2.cell(row=idx, column=4, value=purp).font = bold_font if is_total else regular_font
        ws2.cell(row=idx, column=5, value=crit).font = bold_font if is_total else footnote_font
        
        border_to_use = total_border if is_total else standard_border
        for c in range(1, 6):
            ws2.cell(row=idx, column=c).border = border_to_use

    # Section 5: Funnel Conversion Levers & Milestones
    ws2["A35"] = "5. OUTREACH CONVERSION LEVERS & TUITION MILESTONES"
    ws2["A35"].font = section_font
    ws2["A35"].fill = navy_fill
    ws2.merge_cells("A35:E35")

    conv_headers = ["Conversion / Milestone Lever", "Base Value", "Units", "Standard Target Benchmark", "Model Application"]
    for i, h in enumerate(conv_headers, start=1):
        c = ws2.cell(row=36, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    conv_data = [
        ("Andy Outbound to Discovery Call Rate", 0.12, "Percentage", "10% - 15% across warm cold outreach", "Applied in Outreach Funnel"),
        ("Discovery Call to Free Diagnostic Conversion", 0.60, "Percentage", "50% - 70% with high-value offer", "Applied in Outreach Funnel"),
        ("Diagnostic to Paid Sprint Close Rate", 0.35, "Percentage", "30% - 40% based on exposed CVEs/flaws", "Applied in Outreach Funnel"),
        ("Sprint to Monthly SaaS Retainer Upsell", 0.40, "Percentage", "35% - 50% for ongoing monitoring", "Applied in Outreach Funnel"),
        ("UOWD Winter 2027 Tuition Fee (Due Jan 2027)", 20224, "AED", "University of Wollongong in Dubai", "Target Milestone Bridge"),
        ("UOWD Autumn 2027 Tuition Fee (Due Sep 2027)", 20224, "AED", "University of Wollongong in Dubai", "Second Trimester Milestone"),
        ("Dubai AI Agents Championship Grant", 150000, "USD", "Total non-dilutive grant purse", "Dubai Grant Scenario Sheet")
    ]

    for idx, (param, val, unit, bm, app) in enumerate(conv_data, start=37):
        ws2.cell(row=idx, column=1, value=param).font = regular_font
        c_val = ws2.cell(row=idx, column=2, value=val)
        c_val.font = input_font
        c_val.fill = input_fill
        c_val.alignment = right_align
        if idx in [37, 38, 39, 40]:
            c_val.number_format = FMT_PERCENT
        elif idx in [41, 42]:
            c_val.number_format = FMT_CURR_AED
        elif idx == 43:
            c_val.number_format = FMT_CURR_USD
            
        ws2.cell(row=idx, column=3, value=unit).font = regular_font
        ws2.cell(row=idx, column=4, value=bm).font = regular_font
        ws2.cell(row=idx, column=5, value=app).font = footnote_font
        for c in range(1, 6):
            ws2.cell(row=idx, column=c).border = standard_border

    # -------------------------------------------------------------------------
    # TAB 3: CASH BRIDGE & RUNWAY
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet(title="Cash_Bridge_and_Runway")
    ws3.views.sheetView[0].showGridLines = True

    ws3["A1"] = "NEGATIVESPACE — CRITICAL CASH BRIDGE & TUITION RUNWAY (NOV 2026 – MAY 2027)"
    ws3["A1"].font = title_font
    ws3["A2"] = "Month-by-Month Cash Inflows, Outflows, and UOWD Winter 2027 Tuition Clearance (AED 20,224 Target)"
    ws3["A2"].font = subtitle_font

    cb_headers = [
        "Line Item / Metric", "Month 1 (Nov 26)", "Month 2 (Dec 26)", "Month 3 (Jan 27 - TUITION)", 
        "Month 4 (Feb 27)", "Month 5 (Mar 27)", "Month 6 (Apr 27)", "Month 7 (May 27)", "7-Month Bridge Total"
    ]
    cb_cols = ["A", "B", "C", "D", "E", "F", "G", "H", "I"]

    ws3.row_dimensions[4].height = 25
    for idx, h in enumerate(cb_headers):
        c = ws3.cell(row=4, column=idx+1, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    # Cash Bridge Structure
    ws3.cell(row=5, column=1, value="STARTING CASH BALANCE").font = bold_font
    ws3.cell(row=5, column=2, value="='Assumptions_and_Inputs'!$B$9").font = bold_green_font
    ws3.cell(row=5, column=2).number_format = FMT_CURR_AED
    ws3.cell(row=5, column=2).alignment = right_align
    ws3.cell(row=5, column=2).border = standard_border

    for c_idx in range(3, 9):
        col_letter = cb_cols[c_idx-1]
        prev_col = cb_cols[c_idx-2]
        c = ws3.cell(row=5, column=c_idx, value=f"={prev_col}25")
        c.font = bold_font
        c.number_format = FMT_CURR_AED
        c.alignment = right_align
        c.border = standard_border

    # Total Bridge starting cash = Initial starting cash
    c_tot_start = ws3.cell(row=5, column=9, value="=B5")
    c_tot_start.font = bold_font
    c_tot_start.number_format = FMT_CURR_AED
    c_tot_start.alignment = right_align
    c_tot_start.border = standard_border

    # Inflows Header
    ws3.cell(row=6, column=1, value="CASH INFLOWS (COLLECTIONS)").font = tbl_subhdr_font
    ws3.cell(row=6, column=1).fill = subhdr_fill
    ws3.merge_cells("A6:I6")

    inflow_rows = [
        ("NegativeSpace Optimization Sprints Closed", [2500, 5000, 7500, 7500, 10000, 10000, 12500]),
        ("Starter & Growth SaaS Subscriptions", [0, 365, 1465, 2930, 4760, 6955, 9515]),
        ("Agency Fleet Management Subscriptions", [0, 0, 2560, 2560, 5120, 5120, 7680]),
        ("BUILDBOX Fast-Cash Sprints (Buffer Service)", [2500, 5000, 5000, 2500, 0, 0, 0]),
        ("Non-Dilutive Competition / Grants (Base Conservative)", [0, 0, 0, 0, 0, 0, 0])
    ]

    for r_offset, (item_name, monthly_vals) in enumerate(inflow_rows, start=7):
        ws3.cell(row=r_offset, column=1, value=item_name).font = regular_font
        ws3.cell(row=r_offset, column=1).border = standard_border
        for m_idx, m_val in enumerate(monthly_vals, start=2):
            c = ws3.cell(row=r_offset, column=m_idx, value=m_val)
            c.font = input_font
            if r_offset in [7, 10, 11] and m_val > 0:
                c.fill = input_fill
            c.alignment = right_align
            c.number_format = FMT_CURR_AED
            c.border = standard_border
        # Total column (Col 9 / I)
        c_tot = ws3.cell(row=r_offset, column=9, value=f"=SUM(B{r_offset}:H{r_offset})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_CURR_AED
        c_tot.border = standard_border

    # Total Inflows Row
    ws3.cell(row=12, column=1, value="TOTAL MONTHLY CASH INFLOWS").font = bold_font
    ws3.cell(row=12, column=1).fill = accent_ice_fill
    ws3.cell(row=12, column=1).border = total_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=12, column=c_idx, value=f"=SUM({col_letter}7:{col_letter}11)")
        c.font = bold_font
        c.fill = accent_ice_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    c_tot_in = ws3.cell(row=12, column=9, value="=SUM(I7:I11)")
    c_tot_in.font = bold_font
    c_tot_in.fill = accent_ice_fill
    c_tot_in.alignment = right_align
    c_tot_in.number_format = FMT_CURR_AED
    c_tot_in.border = total_border

    # Outflows Header
    ws3.cell(row=14, column=1, value="CASH OUTFLOWS (DISBURSEMENTS)").font = tbl_subhdr_font
    ws3.cell(row=14, column=1).fill = subhdr_fill
    ws3.merge_cells("A14:I14")

    outflow_rows = [
        ("Developer Tools, GitHub & Vercel Pro", "='Assumptions_and_Inputs'!$B$29+'Assumptions_and_Inputs'!$B$30", True),
        ("Cloud Infrastructure & AI Tokens", [0, 15, 60, 120, 200, 300, 420], False),
        ("Payment Processing Fees (2.9% + Fixed)", "=B12*'Assumptions_and_Inputs'!$B$24", True),
        ("Aashim UAE Local Commute & Living (Dubai)", "='Assumptions_and_Inputs'!$B$31", True),
        ("Navin Hardware & Tech Grant (Gujarat)", "='Assumptions_and_Inputs'!$B$32", True),
        ("Marketing, Domains & Outbound Collateral", [150, 150, 150, 150, 150, 150, 150], False),
        ("UOWD Winter 2027 Tuition Fee (CRITICAL)", [0, 0, 20224, 0, 0, 0, 0], False),
        ("Contingency & Incidentals", [100, 100, 150, 150, 200, 200, 200], False)
    ]

    for r_offset, row_info in enumerate(outflow_rows, start=15):
        item_name = row_info[0]
        ws3.cell(row=r_offset, column=1, value=item_name).font = bold_font if "Tuition" in item_name else regular_font
        ws3.cell(row=r_offset, column=1).border = standard_border

        is_formula_rule = row_info[2]
        val_spec = row_info[1]

        for m_idx in range(2, 9):
            col_letter = cb_cols[m_idx-1]
            c = ws3.cell(row=r_offset, column=m_idx)
            c.border = standard_border
            c.alignment = right_align
            c.number_format = FMT_CURR_AED

            if is_formula_rule:
                if "Payment" in item_name:
                    c.value = f"={col_letter}12*'Assumptions_and_Inputs'!$B$24"
                else:
                    c.value = val_spec
                c.font = ref_font
            else:
                c.value = val_spec[m_idx-2]
                if "Tuition" in item_name and val_spec[m_idx-2] > 0:
                    c.font = bold_font
                    c.fill = alert_fill
                else:
                    c.font = input_font
                    if val_spec[m_idx-2] > 0:
                        c.fill = input_fill

        # Total Column
        c_tot = ws3.cell(row=r_offset, column=9, value=f"=SUM(B{r_offset}:H{r_offset})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_CURR_AED
        c_tot.border = standard_border

    # Total Outflows Row
    ws3.cell(row=23, column=1, value="TOTAL MONTHLY CASH OUTFLOWS").font = bold_font
    ws3.cell(row=23, column=1).fill = accent_ice_fill
    ws3.cell(row=23, column=1).border = total_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=23, column=c_idx, value=f"=SUM({col_letter}15:{col_letter}22)")
        c.font = bold_font
        c.fill = accent_ice_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    c_tot_out = ws3.cell(row=23, column=9, value="=SUM(I15:I22)")
    c_tot_out.font = bold_font
    c_tot_out.fill = accent_ice_fill
    c_tot_out.alignment = right_align
    c_tot_out.number_format = FMT_CURR_AED
    c_tot_out.border = total_border

    # Net Cash Flow (Row 24)
    ws3.cell(row=24, column=1, value="NET MONTHLY CASH SURPLUS / (DEFICIT)").font = bold_font
    ws3.cell(row=24, column=1).border = standard_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=24, column=c_idx, value=f"={col_letter}12-{col_letter}23")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = standard_border
    c_net_tot = ws3.cell(row=24, column=9, value="=I12-I23")
    c_net_tot.font = bold_font
    c_net_tot.alignment = right_align
    c_net_tot.number_format = FMT_CURR_AED
    c_net_tot.border = standard_border

    # Ending Cash Balance (Row 25)
    ws3.cell(row=25, column=1, value="ENDING CASH BALANCE (CUMULATIVE)").font = bold_font
    ws3.cell(row=25, column=1).fill = success_fill
    ws3.cell(row=25, column=1).border = total_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=25, column=c_idx, value=f"={col_letter}5+{col_letter}24")
        c.font = bold_font
        c.fill = success_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    c_end_tot = ws3.cell(row=25, column=9, value="=H25") # Ending balance at end of Month 7
    c_end_tot.font = bold_font
    c_end_tot.fill = success_fill
    c_end_tot.alignment = right_align
    c_end_tot.number_format = FMT_CURR_AED
    c_end_tot.border = total_border

    # Strategic Milestone Check (Row 27-29)
    ws3.cell(row=27, column=1, value="UOWD WINTER TUITION RESERVE TARGET (AED)").font = bold_font
    ws3.cell(row=27, column=1).border = standard_border
    for c_idx in range(2, 9):
        c = ws3.cell(row=27, column=c_idx, value=20224 if c_idx == 4 else 0)
        c.font = input_font if c_idx == 4 else regular_font
        if c_idx == 4:
            c.fill = input_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = standard_border
    c_tuition_tot = ws3.cell(row=27, column=9, value="=D27")
    c_tuition_tot.font = bold_font
    c_tuition_tot.alignment = right_align
    c_tuition_tot.number_format = FMT_CURR_AED
    c_tuition_tot.border = standard_border

    ws3.cell(row=28, column=1, value="CASH BUFFER ABOVE ZERO (SOLVENCY MARGIN)").font = bold_font
    ws3.cell(row=28, column=1).border = standard_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=28, column=c_idx, value=f"={col_letter}25")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = standard_border
    c_buf_tot = ws3.cell(row=28, column=9, value="=I25")
    c_buf_tot.font = bold_font
    c_buf_tot.alignment = right_align
    c_buf_tot.number_format = FMT_CURR_AED
    c_buf_tot.border = standard_border

    ws3.cell(row=29, column=1, value="TUITION CLEARANCE STATUS").font = bold_font
    ws3.cell(row=29, column=1).border = standard_border
    for c_idx in range(2, 9):
        col_letter = cb_cols[c_idx-1]
        c = ws3.cell(row=29, column=c_idx, value=f'=IF({col_letter}25>=0,"SOLVENT","DEFICIT")')
        c.font = bold_font
        c.alignment = center_align
        c.border = standard_border
    c_stat_tot = ws3.cell(row=29, column=9, value='=IF(I25>=0,"SOLVENT","DEFICIT")')
    c_stat_tot.font = bold_font
    c_stat_tot.alignment = center_align
    c_stat_tot.border = standard_border

    # -------------------------------------------------------------------------
    # TAB 4: OUTREACH FUNNEL ECONOMICS
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet(title="Outreach_Funnel_Economics")
    ws4.views.sheetView[0].showGridLines = True

    ws4["A1"] = "NEGATIVESPACE — 50-COMPANY OUTREACH FUNNEL & CONVERSION ECONOMICS"
    ws4["A1"].font = title_font
    ws4["A2"] = "Modeled Conversion Cascade from Andy's 50-Company Prospect Master List into Paid Sprints & Monthly Retainers"
    ws4["A2"].font = subtitle_font

    # Section 1: Campaign Input Levers
    ws4["A4"] = "1. CAMPAIGN BATCH METRICS & OUTREACH CHANNEL SPLIT"
    ws4["A4"].font = section_font
    ws4["A4"].fill = navy_fill
    ws4.merge_cells("A4:F4")

    funnel_in_headers = ["Outreach Parameter", "Batch Volume", "Channel Share", "Daily Outreach Pace", "Primary Platform / Channel", "Target Persona"]
    for i, h in enumerate(funnel_in_headers, start=1):
        c = ws4.cell(row=5, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    funnel_in_rows = [
        ("Cold Calling / Phone Outreach", 20, "=B6/$B$9", "=B6/20", "Direct Mobile / Office Phone", "Founders, CTOs, Tech Leads"),
        ("Cold Email Campaigns", 15, "=B7/$B$9", "=B7/20", "Personalized Direct Work Email", "Founders, VP Engineering"),
        ("Instagram / LinkedIn Direct Messages", 15, "=B8/$B$9", "=B8/20", "IG Business DM & LinkedIn InMail", "Startup Founders, Community Leads"),
        ("Total Prospect Batch Size (1 Month)", "=SUM(B6:B8)", "=SUM(C6:C8)", "=SUM(D6:D8)", "Consolidated CRM Dataset", "High-Propensity AI Companies")
    ]

    for idx, row in enumerate(funnel_in_rows, start=6):
        is_tot = (idx == 9)
        ws4.cell(row=idx, column=1, value=row[0]).font = bold_font if is_tot else regular_font
        
        c_vol = ws4.cell(row=idx, column=2, value=row[1])
        c_vol.alignment = right_align
        c_vol.font = bold_font if is_tot else input_font
        if not is_tot:
            c_vol.fill = input_fill
        c_vol.number_format = FMT_INT
        
        c_share = ws4.cell(row=idx, column=3, value=row[2])
        c_share.alignment = right_align
        c_share.font = bold_font if is_tot else regular_font
        c_share.number_format = FMT_PERCENT
        
        c_pace = ws4.cell(row=idx, column=4, value=row[3])
        c_pace.alignment = right_align
        c_pace.font = bold_font if is_tot else regular_font
        c_pace.number_format = FMT_DEC
        
        ws4.cell(row=idx, column=5, value=row[4]).font = bold_font if is_tot else regular_font
        ws4.cell(row=idx, column=6, value=row[5]).font = bold_font if is_tot else footnote_font
        
        b_style = total_border if is_tot else standard_border
        for c in range(1, 7):
            ws4.cell(row=idx, column=c).border = b_style

    # Section 2: Mathematical Conversion Cascade
    ws4["A11"] = "2. CONVERSION FUNNEL CASCADE PER 50 PROSPECTS"
    ws4["A11"].font = section_font
    ws4["A11"].fill = navy_fill
    ws4.merge_cells("A11:G11")

    cascade_headers = ["Funnel Stage", "Conversion Rate", "Yield (Count)", "Unit Pricing (AED)", "Immediate Revenue (AED)", "Annualized Retainer (AED)", "Cumulative Batch Revenue"]
    for i, h in enumerate(cascade_headers, start=1):
        c = ws4.cell(row=12, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    cascade_data = [
        ("Stage 1: Accounts Contacted", 1.0, "=B9", 0, 0, 0, 0),
        ("Stage 2: Discovery Calls Booked", "='Assumptions_and_Inputs'!$B$37", "=C13*B14", 0, 0, 0, 0),
        ("Stage 3: Free Negative Space Diagnostics", "='Assumptions_and_Inputs'!$B$38", "=C14*B15", "='Assumptions_and_Inputs'!$B$13", 0, 0, 0),
        ("Stage 4: Paid Optimization Sprints Closed", "='Assumptions_and_Inputs'!$B$39", "=C15*B16", "='Assumptions_and_Inputs'!$B$14", "=C16*D16", 0, "=E16"),
        ("Stage 5: Retainer Subscribers Converted", "='Assumptions_and_Inputs'!$B$40", "=C16*B17", "='Assumptions_and_Inputs'!$B$16", 0, "=C17*D17*12", "=G16+F17")
    ]

    for idx, row in enumerate(cascade_data, start=13):
        ws4.cell(row=idx, column=1, value=row[0]).font = bold_font if idx in [16, 17] else regular_font
        
        # Conv Rate
        c_rate = ws4.cell(row=idx, column=2, value=row[1])
        c_rate.alignment = right_align
        c_rate.font = regular_font
        c_rate.number_format = FMT_PERCENT
        
        # Yield Count
        c_yield = ws4.cell(row=idx, column=3, value=row[2])
        c_yield.alignment = right_align
        c_yield.font = bold_font if idx in [16, 17] else regular_font
        c_yield.number_format = FMT_DEC
        
        # Unit Price
        c_price = ws4.cell(row=idx, column=4, value=row[3])
        c_price.alignment = right_align
        c_price.font = ref_font if str(row[3]).startswith("=") else regular_font
        c_price.number_format = FMT_CURR_AED
        
        # Immediate Rev
        c_imm = ws4.cell(row=idx, column=5, value=row[4])
        c_imm.alignment = right_align
        c_imm.font = bold_font
        c_imm.number_format = FMT_CURR_AED
        
        # Annualized
        c_ann = ws4.cell(row=idx, column=6, value=row[5])
        c_ann.alignment = right_align
        c_ann.font = bold_font
        c_ann.number_format = FMT_CURR_AED
        
        # Cumulative
        c_cum = ws4.cell(row=idx, column=7, value=row[6])
        c_cum.alignment = right_align
        c_cum.font = bold_font
        c_cum.number_format = FMT_CURR_AED
        
        for c in range(1, 8):
            ws4.cell(row=idx, column=c).border = standard_border

    # Section 3: Commercial Unit Economics & Pipeline Value
    ws4["A19"] = "3. STRATEGIC PIPELINE UNIT METRICS & TUITION RECOVERY FORMULA"
    ws4["A19"].font = section_font
    ws4["A19"].fill = navy_fill
    ws4.merge_cells("A19:F19")

    unit_metrics = [
        ("Immediate Cash Generated per Contacted Lead", "=E16/B9", "AED per lead", "Direct cash from upfront sprints"),
        ("12-Month LTV Generated per Contacted Lead", "=G17/B9", "AED per lead", "Total 1-year contract value per prospect"),
        ("Leads Required to Cover Jan 2027 Tuition (Immediate Sprints)", "='Assumptions_and_Inputs'!$B$41/B20", "Prospects", "Total outbound contacts needed for tuition clearance"),
        ("Batches of 50 Leads Required for Tuition", "=B22/50", "Batches", "Total 50-lead CRM cycles needed"),
        ("Andy Calling Days Required (at 2.5 leads/day)", "=B22/2.5", "Days", "Total active calling days needed")
    ]

    for idx, (lbl, formula_val, unit, desc) in enumerate(unit_metrics, start=20):
        ws4.cell(row=idx, column=1, value=lbl).font = bold_font
        c_val = ws4.cell(row=idx, column=2, value=formula_val)
        c_val.font = bold_font
        c_val.alignment = right_align
        if idx in [20, 21]:
            c_val.number_format = FMT_DEC_AED
        elif idx in [22, 24]:
            c_val.number_format = FMT_DEC
        elif idx == 23:
            c_val.number_format = FMT_DEC
            
        ws4.cell(row=idx, column=3, value=unit).font = regular_font
        ws4.merge_cells(f"D{idx}:F{idx}")
        ws4.cell(row=idx, column=4, value=desc).font = footnote_font
        for c in range(1, 7):
            ws4.cell(row=idx, column=c).border = standard_border

    # -------------------------------------------------------------------------
    # TAB 5: 12-MONTH PROFORMA
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet(title="12_Month_Proforma")
    ws5.views.sheetView[0].showGridLines = True

    ws5["A1"] = "NEGATIVESPACE — 12-MONTH PROFORMA STATEMENT OF OPERATIONS (NOV 2026 – OCT 2027)"
    ws5["A1"].font = title_font
    ws5["A2"] = "Customer Ramp, Revenue Streams, Direct COGS, Operating Overhead & EBITDA Performance"
    ws5["A2"].font = subtitle_font

    p_headers = [
        "Financial Statement Line Item", "M1 (Nov 26)", "M2 (Dec 26)", "M3 (Jan 27)", "M4 (Feb 27)", 
        "M5 (Mar 27)", "M6 (Apr 27)", "M7 (May 27)", "M8 (Jun 27)", "M9 (Jul 27)", "M10 (Aug 27)", 
        "M11 (Sep 27)", "M12 (Oct 27)", "Full Year Total"
    ]
    p_cols = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N"]

    ws5.row_dimensions[4].height = 25
    for idx, h in enumerate(p_headers):
        c = ws5.cell(row=4, column=idx+1, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    # Section 1: Customer Ramp
    ws5.cell(row=5, column=1, value="1. CUSTOMER ACCOUNT RAMP & RETENTION").font = tbl_subhdr_font
    ws5.cell(row=5, column=1).fill = subhdr_fill
    ws5.merge_cells("A5:N5")

    ramp_rows = [
        ("New 48-Hr Optimization Sprints Closed", [1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7]),
        ("New Monthly SaaS Subscribers Added", [0, 1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5]),
        ("Churned SaaS Subscribers (5% / mo)", [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1])
    ]

    for r_idx, r_data in enumerate(ramp_rows, start=6):
        ws5.cell(row=r_idx, column=1, value=r_data[0]).font = regular_font
        ws5.cell(row=r_idx, column=1).border = standard_border
        for m_idx, val in enumerate(r_data[1], start=2):
            c = ws5.cell(row=r_idx, column=m_idx, value=val)
            c.font = input_font
            c.fill = input_fill
            c.alignment = right_align
            c.number_format = FMT_INT
            c.border = standard_border
        # Total
        c_tot = ws5.cell(row=r_idx, column=14, value=f"=SUM(B{r_idx}:M{r_idx})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_INT
        c_tot.border = standard_border

    # Active retainers row (Row 9)
    ws5.cell(row=9, column=1, value="Total Active Monthly Retainers (Ending)").font = bold_font
    ws5.cell(row=9, column=1).border = standard_border
    ws5.cell(row=9, column=2, value="=B7-B8").font = bold_font
    ws5.cell(row=9, column=2).alignment = right_align
    ws5.cell(row=9, column=2).number_format = FMT_INT
    ws5.cell(row=9, column=2).border = standard_border

    for m_idx in range(3, 14):
        col_letter = p_cols[m_idx-1]
        prev_col = p_cols[m_idx-2]
        c = ws5.cell(row=9, column=m_idx, value=f"={prev_col}9+{col_letter}7-{col_letter}8")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_INT
        c.border = standard_border
    ws5.cell(row=9, column=14, value="=M9").font = bold_font
    ws5.cell(row=9, column=14).alignment = right_align
    ws5.cell(row=9, column=14).number_format = FMT_INT
    ws5.cell(row=9, column=14).border = standard_border

    # Section 2: Revenue
    ws5.cell(row=11, column=1, value="2. GROSS REVENUE STREAMS (AED)").font = tbl_subhdr_font
    ws5.cell(row=11, column=1).fill = subhdr_fill
    ws5.merge_cells("A11:N11")

    rev_streams = [
        ("Optimization Sprints Revenue", "=B6*'Assumptions_and_Inputs'!$B$14"),
        ("Starter Space SaaS (AED 365/mo)", "=ROUND(B9*0.4,0)*'Assumptions_and_Inputs'!$B$15"),
        ("Growth Space SaaS (AED 1,100/mo)", "=ROUND(B9*0.4,0)*'Assumptions_and_Inputs'!$B$16"),
        ("Agency Fleet Licenses (AED 2,560/mo)", "=ROUND(B9*0.15,0)*'Assumptions_and_Inputs'!$B$17"),
        ("Enterprise Custom Clusters (AED 6,500/mo)", "=ROUND(B9*0.05,0)*'Assumptions_and_Inputs'!$B$18"),
        ("BUILDBOX Fast-Cash Support Services", [2500, 5000, 5000, 2500, 0, 0, 0, 0, 0, 0, 0, 0])
    ]

    for r_idx, r_info in enumerate(rev_streams, start=12):
        ws5.cell(row=r_idx, column=1, value=r_info[0]).font = regular_font
        ws5.cell(row=r_idx, column=1).border = standard_border

        if isinstance(r_info[1], list):
            for m_idx, v in enumerate(r_info[1], start=2):
                c = ws5.cell(row=r_idx, column=m_idx, value=v)
                c.font = input_font
                if v > 0:
                    c.fill = input_fill
                c.alignment = right_align
                c.number_format = FMT_CURR_AED
                c.border = standard_border
        else:
            formula_template = r_info[1]
            for m_idx in range(2, 14):
                col_letter = p_cols[m_idx-1]
                f_str = formula_template.replace("B6", f"{col_letter}6").replace("B9", f"{col_letter}9")
                c = ws5.cell(row=r_idx, column=m_idx, value=f_str)
                c.font = regular_font
                c.alignment = right_align
                c.number_format = FMT_CURR_AED
                c.border = standard_border
        # Total
        c_tot = ws5.cell(row=r_idx, column=14, value=f"=SUM(B{r_idx}:M{r_idx})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_CURR_AED
        c_tot.border = standard_border

    # Total Gross Revenue (Row 18)
    ws5.cell(row=18, column=1, value="TOTAL GROSS REVENUE").font = bold_font
    ws5.cell(row=18, column=1).fill = accent_ice_fill
    ws5.cell(row=18, column=1).border = total_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=18, column=m_idx, value=f"=SUM({col_letter}12:{col_letter}17)")
        c.font = bold_font
        c.fill = accent_ice_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    c_tot_rev = ws5.cell(row=18, column=14, value="=SUM(N12:N17)")
    c_tot_rev.font = bold_font
    c_tot_rev.fill = accent_ice_fill
    c_tot_rev.alignment = right_align
    c_tot_rev.number_format = FMT_CURR_AED
    c_tot_rev.border = total_border

    # Section 3: Cost of Goods Sold (COGS)
    ws5.cell(row=19, column=1, value="3. COST OF GOODS SOLD & HOSTING (AED)").font = tbl_subhdr_font
    ws5.cell(row=19, column=1).fill = subhdr_fill
    ws5.merge_cells("A19:N19")

    cogs_streams = [
        ("Compute & Gemini Inference API Costs", "=B9*'Assumptions_and_Inputs'!$B$23*20"),
        ("Payment Processing & Gateway Fees", "=B18*'Assumptions_and_Inputs'!$B$24")
    ]

    for r_idx, (cogs_name, cogs_formula) in enumerate(cogs_streams, start=20):
        ws5.cell(row=r_idx, column=1, value=cogs_name).font = regular_font
        ws5.cell(row=r_idx, column=1).border = standard_border
        for m_idx in range(2, 14):
            col_letter = p_cols[m_idx-1]
            f_str = cogs_formula.replace("B9", f"{col_letter}9").replace("B18", f"{col_letter}18")
            c = ws5.cell(row=r_idx, column=m_idx, value=f_str)
            c.font = regular_font
            c.alignment = right_align
            c.number_format = FMT_CURR_AED
            c.border = standard_border
        c_tot = ws5.cell(row=r_idx, column=14, value=f"=SUM(B{r_idx}:M{r_idx})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_CURR_AED
        c_tot.border = standard_border

    # Total COGS (Row 22)
    ws5.cell(row=22, column=1, value="TOTAL COST OF GOODS SOLD").font = bold_font
    ws5.cell(row=22, column=1).border = standard_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=22, column=m_idx, value=f"=SUM({col_letter}20:{col_letter}21)")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = standard_border
    ws5.cell(row=22, column=14, value="=SUM(N20:N21)").font = bold_font
    ws5.cell(row=22, column=14).alignment = right_align
    ws5.cell(row=22, column=14).number_format = FMT_CURR_AED
    ws5.cell(row=22, column=14).border = standard_border

    # Gross Profit (Row 23)
    ws5.cell(row=23, column=1, value="GROSS OPERATING PROFIT").font = bold_font
    ws5.cell(row=23, column=1).fill = accent_ice_fill
    ws5.cell(row=23, column=1).border = total_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=23, column=m_idx, value=f"={col_letter}18-{col_letter}22")
        c.font = bold_font
        c.fill = accent_ice_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    ws5.cell(row=23, column=14, value="=N18-N22").font = bold_font
    ws5.cell(row=23, column=14).fill = accent_ice_fill
    ws5.cell(row=23, column=14).alignment = right_align
    ws5.cell(row=23, column=14).number_format = FMT_CURR_AED
    ws5.cell(row=23, column=14).border = total_border

    # Section 4: Operating Expenses (OpEx)
    ws5.cell(row=24, column=1, value="4. OPERATING OVERHEAD & FOUNDER SUSTENANCE (AED)").font = tbl_subhdr_font
    ws5.cell(row=24, column=1).fill = subhdr_fill
    ws5.merge_cells("A24:N24")

    opex_p_streams = [
        ("Fixed Tooling, Hosting & Domains", "='Assumptions_and_Inputs'!$B$29+'Assumptions_and_Inputs'!$B$30"),
        ("Aashim UAE Living & Commute Stipend", "='Assumptions_and_Inputs'!$B$31"),
        ("Navin Hardware & Tech Grant (Gujarat)", "='Assumptions_and_Inputs'!$B$32"),
        ("Marketing, Outreach & Incidentals", [250, 250, 250, 300, 300, 350, 350, 400, 400, 450, 500, 500])
    ]

    for r_idx, (op_name, op_spec) in enumerate(opex_p_streams, start=25):
        ws5.cell(row=r_idx, column=1, value=op_name).font = regular_font
        ws5.cell(row=r_idx, column=1).border = standard_border

        if isinstance(op_spec, list):
            for m_idx, v in enumerate(op_spec, start=2):
                c = ws5.cell(row=r_idx, column=m_idx, value=v)
                c.font = input_font
                c.fill = input_fill
                c.alignment = right_align
                c.number_format = FMT_CURR_AED
                c.border = standard_border
        else:
            for m_idx in range(2, 14):
                c = ws5.cell(row=r_idx, column=m_idx, value=op_spec)
                c.font = ref_font
                c.alignment = right_align
                c.number_format = FMT_CURR_AED
                c.border = standard_border
        c_tot = ws5.cell(row=r_idx, column=14, value=f"=SUM(B{r_idx}:M{r_idx})")
        c_tot.font = bold_font
        c_tot.alignment = right_align
        c_tot.number_format = FMT_CURR_AED
        c_tot.border = standard_border

    # Total OpEx (Row 29)
    ws5.cell(row=29, column=1, value="TOTAL OPERATING EXPENSES").font = bold_font
    ws5.cell(row=29, column=1).border = standard_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=29, column=m_idx, value=f"=SUM({col_letter}25:{col_letter}28)")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = standard_border
    ws5.cell(row=29, column=14, value="=SUM(N25:N28)").font = bold_font
    ws5.cell(row=29, column=14).alignment = right_align
    ws5.cell(row=29, column=14).number_format = FMT_CURR_AED
    ws5.cell(row=29, column=14).border = standard_border

    # Net Operating Income / EBITDA (Row 30)
    ws5.cell(row=30, column=1, value="NET OPERATING INCOME (EBITDA)").font = bold_font
    ws5.cell(row=30, column=1).fill = success_fill
    ws5.cell(row=30, column=1).border = total_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=30, column=m_idx, value=f"={col_letter}23-{col_letter}29")
        c.font = bold_font
        c.fill = success_fill
        c.alignment = right_align
        c.number_format = FMT_CURR_AED
        c.border = total_border
    ws5.cell(row=30, column=14, value="=N23-N29").font = bold_font
    ws5.cell(row=30, column=14).fill = success_fill
    ws5.cell(row=30, column=14).alignment = right_align
    ws5.cell(row=30, column=14).number_format = FMT_CURR_AED
    ws5.cell(row=30, column=14).border = total_border

    # Net Margin % (Row 31)
    ws5.cell(row=31, column=1, value="NET OPERATING MARGIN %").font = bold_font
    ws5.cell(row=31, column=1).border = standard_border
    for m_idx in range(2, 14):
        col_letter = p_cols[m_idx-1]
        c = ws5.cell(row=31, column=m_idx, value=f"={col_letter}30/{col_letter}18")
        c.font = bold_font
        c.alignment = right_align
        c.number_format = FMT_PERCENT
        c.border = standard_border
    ws5.cell(row=31, column=14, value="=N30/N18").font = bold_font
    ws5.cell(row=31, column=14).alignment = right_align
    ws5.cell(row=31, column=14).number_format = FMT_PERCENT
    ws5.cell(row=31, column=14).border = standard_border

    # -------------------------------------------------------------------------
    # TAB 6: DUBAI GRANT SCENARIOS
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet(title="Dubai_Grant_Scenario")
    ws6.views.sheetView[0].showGridLines = True

    ws6["A1"] = "NEGATIVESPACE — DUBAI AI AGENTS CHAMPIONSHIP GRANT WATERFALL"
    ws6["A1"].font = title_font
    ws6["A2"] = "Modeling USD 150,000 (AED 550,875) Non-Dilutive Grant: Five-Person Team Split"
    ws6["A2"].font = subtitle_font

    # Section 1: Overview
    ws6["A4"] = "1. GRANT OVERVIEW & RESERVE ALLOCATIONS"
    ws6["A4"].font = section_font
    ws6["A4"].fill = navy_fill
    ws6.merge_cells("A4:E4")

    grant_headers = ["Grant Component", "Allocation %", "Amount (USD)", "Amount (AED)", "Strategic Deployment Objective"]
    for i, h in enumerate(grant_headers, start=1):
        c = ws6.cell(row=5, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    grant_rows = [
        ("Gross Competition Grant Purse", 1.0, "='Assumptions_and_Inputs'!$B$43", "=C6*'Assumptions_and_Inputs'!$B$6", "Dubai AI Agents Championship (Youth Track)"),
        ("Legal, Compliance & UAE Trade License", 0.08, "=C6*B7", "=D6*B7", "Dubai AI Campus / DED Tech License & Corporate Setup"),
        ("R&D, Model Fine-Tuning & Cloud Infrastructure", 0.12, "=C6*B8", "=D6*B8", "Google Cloud / TPU / Dedicated Cluster Reserve"),
        ("Total Company Operations Reserve", "=SUM(B7:B8)", "=SUM(C7:C8)", "=SUM(D7:D8)", "Off-the-top company reserve before founder pool"),
        ("Net Distributable Founder / Team Pool", "=B6-B9", "=C6-C9", "=D6-D9", "Available for founder equity & performance distribution")
    ]

    for idx, (comp, pct, usd, aed, obj) in enumerate(grant_rows, start=6):
        is_tot = (idx in [9, 10])
        ws6.cell(row=idx, column=1, value=comp).font = bold_font if is_tot else regular_font
        
        c_pct = ws6.cell(row=idx, column=2, value=pct)
        c_pct.alignment = right_align
        c_pct.font = bold_font if is_tot else regular_font
        c_pct.number_format = FMT_PERCENT
        
        c_usd = ws6.cell(row=idx, column=3, value=usd)
        c_usd.alignment = right_align
        c_usd.font = bold_font if is_tot else regular_font
        c_usd.number_format = FMT_CURR_USD
        
        c_aed = ws6.cell(row=idx, column=4, value=aed)
        c_aed.alignment = right_align
        c_aed.font = bold_font if is_tot else regular_font
        c_aed.number_format = FMT_CURR_AED
        
        ws6.cell(row=idx, column=5, value=obj).font = bold_font if is_tot else footnote_font
        
        b_style = total_border if is_tot else standard_border
        for c in range(1, 6):
            ws6.cell(row=idx, column=c).border = b_style

    # Section 2: Team split
    ws6["A12"] = "2. FIVE-PERSON TEAM SPLIT (CONTRIBUTOR VESTING)"
    ws6["A12"].font = section_font
    ws6["A12"].fill = navy_fill
    ws6.merge_cells("A12:G12")

    scen_headers = ["Beneficiary / Role", "Pool Share %", "Grant Payout (USD)", "Grant Payout (AED)", "Equivalent (INR)", "UOWD Tuition Impact", "Living Runway Impact"]
    for i, h in enumerate(scen_headers, start=1):
        c = ws6.cell(row=13, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    team_rows = [
        ("Aashim Ahamed (Co-Founder & Product Lead)", 0.30, "=C10*B14", "=D10*B14", "=D14*'Assumptions_and_Inputs'!$B$7", "Covers ~6.5 trimesters of UOWD tuition", "Substantial runway, requires retained SaaS profit"),
        ("Navin Kumar Rai (Co-Founder & AI Architect)", 0.25, "=C10*B15", "=D10*B15", "=D15*'Assumptions_and_Inputs'!$B$7", "Marwadi Univ fee fully cleared (~₹2.4M)", "Generational runway for Indian student"),
        ("Andy Haokip (Co-Founder & GTM Lead)", 0.15, "=C10*B16", "=D10*B16", "=D16*'Assumptions_and_Inputs'!$B$7", "Competitive student stipend", "Performance-vested on CRM conversion"),
        ("Purvansh Joshi (Co-Founder & Cloud Infrastructure Lead)", 0.15, "=C10*B17", "=D10*B17", "=D17*'Assumptions_and_Inputs'!$B$7", "Competitive student stipend", "Milestone-vested on hosting & deployment"),
        ("Archit Mittal (Core Engineer, Evaluation & AI Systems)", 0.15, "=C10*B18", "=D10*B18", "=D18*'Assumptions_and_Inputs'!$B$7", "Competitive student stipend", "Milestone-vested on evaluation & DSPy benchmark"),
        ("Total Team Allocation", "=SUM(B14:B18)", "=SUM(C14:C18)", "=SUM(D14:D18)", "=SUM(E14:E18)", "100% of the team pool", "")
    ]

    for idx, row in enumerate(team_rows, start=14):
        is_tot = (idx == 19)
        ws6.cell(row=idx, column=1, value=row[0]).font = bold_font if is_tot else regular_font
        
        c_pct = ws6.cell(row=idx, column=2, value=row[1])
        c_pct.alignment = right_align
        c_pct.font = bold_font if is_tot else regular_font
        c_pct.number_format = FMT_PERCENT
        
        c_usd = ws6.cell(row=idx, column=3, value=row[2])
        c_usd.alignment = right_align
        c_usd.font = bold_font if is_tot else regular_font
        c_usd.number_format = FMT_CURR_USD
        
        c_aed = ws6.cell(row=idx, column=4, value=row[3])
        c_aed.alignment = right_align
        c_aed.font = bold_font if is_tot else regular_font
        c_aed.number_format = FMT_CURR_AED
        
        c_inr = ws6.cell(row=idx, column=5, value=row[4])
        c_inr.alignment = right_align
        c_inr.font = bold_font if is_tot else regular_font
        c_inr.number_format = FMT_CURR_INR
        
        ws6.cell(row=idx, column=6, value=row[5]).font = bold_font if is_tot else footnote_font
        ws6.cell(row=idx, column=7, value=row[6]).font = bold_font if is_tot else footnote_font
        
        b_style = total_border if is_tot else standard_border
        for c in range(1, 8):
            ws6.cell(row=idx, column=c).border = b_style

    # Section 3: Reverse Vesting Governance
    ws6["A21"] = "3. NON-DILUTIVE GRANT TRANCHE RELEASE & REVERSE VESTING SCHEDULE"
    ws6["A21"].font = section_font
    ws6["A21"].fill = navy_fill
    ws6.merge_cells("A21:F21")

    vesting_headers = ["Disbursement Tranche", "Release Condition / Milestone", "% of Grant", "Tranche Amount (USD)", "Tranche Amount (AED)", "Target Date"]
    for i, h in enumerate(vesting_headers, start=1):
        c = ws6.cell(row=22, column=i, value=h)
        c.font = tbl_header_font
        c.fill = dark_slate_fill
        c.alignment = header_align
        c.border = header_border

    vesting_data = [
        ("Tranche 1: Upfront Mobilization", "Grant signing & UAE trade entity formation", 0.30, "=C6*C23", "=D6*C23", "15-Jan-2027"),
        ("Tranche 2: Alpha Engine & 5 Paid Sprints", "Full negative space engine deployed & 5 client audits closed", 0.30, "=C6*C24", "=D6*C24", "15-Apr-2027"),
        ("Tranche 3: Production Beta & 20 Retainers", "Autonomous monitoring pipeline live with 20 recurring clients", 0.25, "=C6*C25", "=D6*C25", "15-Jul-2027"),
        ("Tranche 4: Final Showcase & Enterprise SLA", "Final presentation at Dubai AI Week & SOC2 compliance roadmap", 0.15, "=C6*C26", "=D6*C26", "15-Oct-2027"),
        ("Total Grant Release Schedule", "100% Performance Milestones Verified", "=SUM(C23:C26)", "=SUM(D23:D26)", "=SUM(E23:E26)", "Full Year Delivery")
    ]

    for idx, row in enumerate(vesting_data, start=23):
        is_tot = (idx == 27)
        ws6.cell(row=idx, column=1, value=row[0]).font = bold_font if is_tot else regular_font
        ws6.cell(row=idx, column=2, value=row[1]).font = bold_font if is_tot else footnote_font
        
        c_pct = ws6.cell(row=idx, column=3, value=row[2])
        c_pct.alignment = right_align
        c_pct.font = bold_font if is_tot else regular_font
        c_pct.number_format = FMT_PERCENT
        
        c_usd = ws6.cell(row=idx, column=4, value=row[3])
        c_usd.alignment = right_align
        c_usd.font = bold_font if is_tot else regular_font
        c_usd.number_format = FMT_CURR_USD
        
        c_aed = ws6.cell(row=idx, column=5, value=row[4])
        c_aed.alignment = right_align
        c_aed.font = bold_font if is_tot else regular_font
        c_aed.number_format = FMT_CURR_AED
        
        c_dt = ws6.cell(row=idx, column=6, value=row[5])
        c_dt.alignment = center_align
        c_dt.font = bold_font if is_tot else regular_font
        
        b_style = total_border if is_tot else standard_border
        for c in range(1, 7):
            ws6.cell(row=idx, column=c).border = b_style

    # -------------------------------------------------------------------------
    # AUTO-FIT COLUMN WIDTHS ACROSS ALL WORKSHEETS
    # -------------------------------------------------------------------------
    for ws in wb.worksheets:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.value:
                    val_str = str(cell.value)
                    if cell.row in [1, 2, 19, 20, 21, 22, 23] and ws.title == "Executive_Summary":
                        continue
                    if len(val_str) > max_len and not val_str.startswith("="):
                        max_len = len(val_str)
                    elif str(cell.value).startswith("="):
                        max_len = max(max_len, 14)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 13)
        ws.column_dimensions['A'].width = max(ws.column_dimensions['A'].width, 36)

    # Specific worksheet width overrides for readability
    ws1.column_dimensions['A'].width = 38
    ws1.column_dimensions['B'].width = 16
    ws1.column_dimensions['C'].width = 16
    ws1.column_dimensions['D'].width = 16
    ws1.column_dimensions['E'].width = 18
    ws1.column_dimensions['F'].width = 18
    ws1.column_dimensions['G'].width = 20
    ws1.column_dimensions['H'].width = 20

    ws2.column_dimensions['A'].width = 42
    ws2.column_dimensions['B'].width = 18
    ws2.column_dimensions['C'].width = 18
    ws2.column_dimensions['D'].width = 18
    ws2.column_dimensions['E'].width = 22
    ws2.column_dimensions['F'].width = 35
    ws2.column_dimensions['G'].width = 38

    ws3.column_dimensions['A'].width = 44
    for col_c in ["B", "C", "D", "E", "F", "G", "H", "I"]:
        ws3.column_dimensions[col_c].width = 18

    ws4.column_dimensions['A'].width = 44
    ws4.column_dimensions['B'].width = 18
    ws4.column_dimensions['C'].width = 18
    ws4.column_dimensions['D'].width = 18
    ws4.column_dimensions['E'].width = 22
    ws4.column_dimensions['F'].width = 24
    ws4.column_dimensions['G'].width = 24

    ws5.column_dimensions['A'].width = 42
    for col_c in p_cols[1:]:
        ws5.column_dimensions[col_c].width = 16

    ws6.column_dimensions['A'].width = 44
    ws6.column_dimensions['B'].width = 16
    ws6.column_dimensions['C'].width = 20
    ws6.column_dimensions['D'].width = 20
    ws6.column_dimensions['E'].width = 20
    ws6.column_dimensions['F'].width = 34
    ws6.column_dimensions['G'].width = 34

    output_path = Path(__file__).with_name("NegativeSpace_Master_Financial_and_Operations_Model.xlsx")
    wb.save(output_path)
    print(f"Successfully generated: {output_path}")

if __name__ == "__main__":
    build_negativespace_model()
