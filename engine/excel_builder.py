"""8-tab institutional live-formula Excel evidence workbook builder.

Formatting conventions:
- Calibri font throughout
- Navy (#1B365D) title banners with white bold text
- Slate (#335C67) table headers with white bold text
- Blue (#0000FF) raw input cells, Black (#000000) formulas, Green (#008000) cross-sheet links
- Frozen panes and auto-fit column widths on every sheet
- Standard LibreOffice-compatible Excel formulas (SUM, AVERAGE, MEDIAN, COUNTIF, IF, IFERROR, ABS, RANK, LOG10)
"""

from __future__ import annotations

from typing import Any, Dict, List

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

NAVY = "1B365D"
SLATE = "335C67"
LIGHT_BG = "F4F6F8"
ZEBRA_BG = "F9FAFB"
BORDER_COLOR = "D0D7DE"

RED_FILL = PatternFill("solid", fgColor="FADBD8")
AMBER_FILL = PatternFill("solid", fgColor="FCF3CF")
GREEN_FILL = PatternFill("solid", fgColor="D5F5E3")
GRAY_FILL = PatternFill("solid", fgColor="EAECEE")
NAVY_FILL = PatternFill("solid", fgColor=NAVY)
SLATE_FILL = PatternFill("solid", fgColor=SLATE)
SUBHEADER_FILL = PatternFill("solid", fgColor="D6E4F0")
ZEBRA_FILL = PatternFill("solid", fgColor=ZEBRA_BG)
WARN_FILL = PatternFill("solid", fgColor="FEF9E7")

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="E8EEF5")
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_SECTION = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_INPUT = Font(name="Calibri", size=10, color="0000FF")
FONT_FORMULA = Font(name="Calibri", size=10, color="000000")
FONT_FORMULA_BOLD = Font(name="Calibri", size=10, bold=True, color="000000")
FONT_LINK = Font(name="Calibri", size=10, color="008000")
FONT_LINK_BOLD = Font(name="Calibri", size=10, bold=True, color="008000")
FONT_TEXT = Font(name="Calibri", size=10, color="1F2937")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1F2937")
FONT_DISCLAIMER = Font(name="Calibri", size=9, italic=True, color="7B241C")

THIN_SIDE = Side(style="thin", color=BORDER_COLOR)
MED_BOTTOM = Side(style="medium", color=NAVY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=THIN_SIDE, bottom=MED_BOTTOM, left=THIN_SIDE, right=THIN_SIDE)

FMT_CURRENCY = "$#,##0.00"
FMT_INT = "#,##0"
FMT_PCT = "0.0%"
FMT_DEC2 = "0.00"
FMT_DEC4 = "0.0000"


def _add_banner(ws, title: str, subtitle: str, max_col: int) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c1.font = FONT_TITLE
    c2.font = FONT_SUBTITLE
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for r in (1, 2):
        for col in range(1, max_col + 1):
            ws.cell(row=r, column=col).fill = NAVY_FILL
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20


def _style_header_row(ws, row_idx: int, headers: List[str]) -> None:
    for col_idx, text in enumerate(headers, start=1):
        c = ws.cell(row=row_idx, column=col_idx, value=text)
        c.font = FONT_HEADER
        c.fill = SLATE_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = CELL_BORDER
    ws.row_dimensions[row_idx].height = 24


def _status_fill(status_str: str) -> PatternFill:
    s = status_str.upper()
    if "HIGH" in s:
        return RED_FILL
    if "MEDIUM" in s:
        return AMBER_FILL
    if "CLEAR" in s:
        return GREEN_FILL
    return GRAY_FILL


def _autofit_columns(ws, min_width: int = 12, max_width: int = 52) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_width
        for cell in col:
            if cell.row in (1, 2):
                continue
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                best = max(best, 15)
            else:
                lines = s.split("\n")
                longest = max((len(line) for line in lines), default=0)
                best = max(best, min(max_width, longest + 3))
        ws.column_dimensions[col_letter].width = best


def build_evidence_workbook(result: Dict[str, Any], out_path: str) -> str:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    tests = result["tests"]
    t1, t2, t3, t4, t5 = tests[0], tests[1], tests[2], tests[3], tests[4]
    counts = result["counts"]
    subject = result["subject"]
    gen_at = result["generated_at"]

    # =========================================================================
    # TAB 1: Executive Summary
    # =========================================================================
    ws_exec = wb.create_sheet("Executive Summary")
    _add_banner(
        ws_exec,
        f"PUBLIC INTEGRITY EVIDENCE WORKBOOK — {subject.upper()}",
        f"Generated {gen_at} | Clean-Room Public-Records Statistical Screening & Evidence Ledger",
        6,
    )
    ws_exec.freeze_panes = "A4"

    meta_rows = [
        ("Investigation Subject", subject),
        ("Run Timestamp", gen_at),
        ("Records Screened (Total Rows)", counts["total_rows"]),
        ("Positive-Amount Rows Screened", counts["positive_rows"]),
        ("Distinct Entities Screened", counts["distinct_entities"]),
        ("Date Coverage", f"{counts['date_min']} to {counts['date_max']}"),
        ("Total Screened Dollar Volume", counts["total_spend"]),
    ]
    ws_exec.cell(row=4, column=1, value="INVESTIGATION OVERVIEW").font = FONT_SECTION
    for i, (lbl, val) in enumerate(meta_rows, start=5):
        c_lbl = ws_exec.cell(row=i, column=1, value=lbl)
        c_lbl.font = FONT_BOLD
        c_lbl.fill = SUBHEADER_FILL
        c_lbl.border = CELL_BORDER
        ws_exec.merge_cells(start_row=i, start_column=1, end_row=i, end_column=2)
        ws_exec.cell(row=i, column=2).border = CELL_BORDER

        c_val = ws_exec.cell(row=i, column=3, value=val)
        c_val.font = FONT_INPUT
        c_val.border = CELL_BORDER
        ws_exec.merge_cells(start_row=i, start_column=3, end_row=i, end_column=6)
        for cc in range(4, 7):
            ws_exec.cell(row=i, column=cc).border = CELL_BORDER
        if lbl == "Total Screened Dollar Volume":
            c_val.number_format = FMT_CURRENCY
        elif isinstance(val, int):
            c_val.number_format = FMT_INT

    ws_exec.cell(row=13, column=1, value="LIVE SIGNAL SUMMARY (CROSS-LINKED TO SIGNAL SCORECARD)").font = FONT_SECTION
    _style_header_row(ws_exec, 14, ["Metric", "Count / Value", "Formula Source", "Interpretation", "", ""])
    ws_exec.merge_cells("D14:F14")

    summary_formulas = [
        (
            "Overall Flag Tier",
            '''=IF('Signal Scorecard'!C11>0,"ELEVATED REVIEW — HIGH FLAGS",IF('Signal Scorecard'!C12>0,"TARGETED REVIEW — MODERATE FLAGS",IF('Signal Scorecard'!C13>0,"BASELINE CLEAR","INSUFFICIENT DATA")))''',
            "Signal Scorecard",
            "Auto-derived from live test counts",
            None,
        ),
        (
            "Tests Flagged — HIGH",
            "='Signal Scorecard'!C11",
            "Signal Scorecard!C11",
            "Priority statistical flags or public-records leads",
            FMT_INT,
        ),
        (
            "Tests Flagged — MEDIUM",
            "='Signal Scorecard'!C12",
            "Signal Scorecard!C12",
            "Moderate anomalies warranting targeted review",
            FMT_INT,
        ),
        (
            "Tests Clear",
            "='Signal Scorecard'!C13",
            "Signal Scorecard!C13",
            "Within baseline screening thresholds",
            FMT_INT,
        ),
        (
            "Tests Held Back (Insufficient Data)",
            "='Signal Scorecard'!C14",
            "Signal Scorecard!C14",
            "Suppressed by minimum-sample QA guardrails",
            FMT_INT,
        ),
        (
            "Total Evidence Ledger Entries",
            '''=COUNTIF('Evidence Ledger'!A5:A200,"FLAG-*")''',
            "Evidence Ledger",
            "Claim-by-claim cited flags & leads",
            FMT_INT,
        ),
    ]
    for offset, (m_lbl, m_formula, m_src, m_note, num_fmt) in enumerate(summary_formulas):
        r = 15 + offset
        c1 = ws_exec.cell(row=r, column=1, value=m_lbl)
        c1.font = FONT_BOLD
        c1.border = CELL_BORDER
        c2 = ws_exec.cell(row=r, column=2, value=m_formula)
        c2.font = FONT_LINK_BOLD if offset == 0 else FONT_LINK
        c2.border = CELL_BORDER
        if num_fmt:
            c2.number_format = num_fmt
        c3 = ws_exec.cell(row=r, column=3, value=m_src)
        c3.font = FONT_TEXT
        c3.border = CELL_BORDER
        ws_exec.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
        c4 = ws_exec.cell(row=r, column=4, value=m_note)
        c4.font = FONT_TEXT
        for cc in range(4, 7):
            ws_exec.cell(row=r, column=cc).border = CELL_BORDER

    ws_exec.merge_cells("A22:F22")
    c_warn = ws_exec.cell(
        row=22,
        column=1,
        value='=IF(B19>=3,"CONFIDENCE WARNING: 3+ statistical tests were held back due to small sample size or missing entity-lookup JSON. Treat conclusions as preliminary.",IF(B19>=1,"DATA COMPLETENESS NOTE: "&B19&" test(s) held back by minimum-sample guardrails. See Signal Scorecard for details.","DATA COMPLETENESS: All core screening modules met minimum sample thresholds."))',
    )
    c_warn.font = FONT_FORMULA_BOLD
    c_warn.fill = WARN_FILL
    c_warn.alignment = Alignment(wrap_text=True, vertical="center")
    for cc in range(1, 7):
        ws_exec.cell(row=22, column=cc).fill = WARN_FILL
        ws_exec.cell(row=22, column=cc).border = CELL_BORDER
    ws_exec.row_dimensions[22].height = 30

    ws_exec.merge_cells("A24:F25")
    c_disc = ws_exec.cell(row=24, column=1, value="MANDATORY NOTICE: " + result["disclaimer"])
    c_disc.font = FONT_DISCLAIMER
    c_disc.alignment = Alignment(wrap_text=True, vertical="center")
    for rr in (24, 25):
        for cc in range(1, 7):
            ws_exec.cell(row=rr, column=cc).fill = RED_FILL
            ws_exec.cell(row=rr, column=cc).border = CELL_BORDER

    # =========================================================================
    # TAB 2: Signal Scorecard
    # =========================================================================
    ws_sc = wb.create_sheet("Signal Scorecard")
    _add_banner(
        ws_sc,
        "SIGNAL SCORECARD — STATISTICAL & INTEGRITY TESTS",
        f"Subject: {subject} | Tests with insufficient sample size are explicitly HELD BACK.",
        7,
    )
    ws_sc.freeze_panes = "A5"
    _style_header_row(
        ws_sc,
        4,
        ["Test ID", "Screening Test", "Sample N", "Status", "Observed Metric", "Screening Threshold", "Plain-English Summary"],
    )

    for idx, t in enumerate(tests, start=5):
        vals = [
            t["test_id"],
            t["test_name"],
            t["sample_n"],
            t["status"],
            t["observed_metric"],
            t["threshold"],
            t["summary"],
        ]
        for col_idx, v in enumerate(vals, start=1):
            c = ws_sc.cell(row=idx, column=col_idx, value=v)
            c.font = FONT_INPUT if col_idx == 3 else (FONT_BOLD if col_idx == 4 else FONT_TEXT)
            c.border = CELL_BORDER
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if col_idx == 3:
                c.number_format = FMT_INT
            if col_idx == 4:
                c.fill = _status_fill(str(v))
        ws_sc.row_dimensions[idx].height = 30

    ws_sc.cell(row=10, column=1, value="SCORECARD TOTALS (LIVE FORMULAS)").font = FONT_SECTION
    totals_spec = [
        (11, "Flagged — HIGH", '=COUNTIF(D5:D9,"FLAGGED - HIGH")'),
        (12, "Flagged — MEDIUM", '=COUNTIF(D5:D9,"FLAGGED - MEDIUM")'),
        (13, "Clear", '=COUNTIF(D5:D9,"CLEAR")'),
        (14, "Held Back — Insufficient Data", '=COUNTIF(D5:D9,"HELD BACK*")'),
        (15, "Total Tests Evaluated", "=SUM(C11:C14)"),
    ]
    for r_idx, lbl, form in totals_spec:
        c_l = ws_sc.cell(row=r_idx, column=2, value=lbl)
        c_l.font = FONT_BOLD
        c_l.border = TOTAL_BORDER if r_idx == 15 else CELL_BORDER
        c_f = ws_sc.cell(row=r_idx, column=3, value=form)
        c_f.font = FONT_FORMULA_BOLD if r_idx == 15 else FONT_FORMULA
        c_f.number_format = FMT_INT
        c_f.border = TOTAL_BORDER if r_idx == 15 else CELL_BORDER

    # =========================================================================
    # TAB 3: Outlier Records
    # =========================================================================
    ws_out = wb.create_sheet("Outlier Records")
    _add_banner(
        ws_out,
        "PEER-GROUP & CONCENTRATION OUTLIER RECORDS",
        f"Subject: {subject} | Live Excel formulas compute Rank, Ratio to Peer Median, and Share of Total Spend.",
        10,
    )
    ws_out.freeze_panes = "A7"

    ws_out.cell(row=3, column=1, value="Peer Median Entity Spend:").font = FONT_BOLD
    c_med = ws_out.cell(row=3, column=3, value=t1.get("peer_median_entity_spend", 0.0))
    c_med.font = FONT_INPUT
    c_med.number_format = FMT_CURRENCY

    ws_out.cell(row=4, column=1, value="Grand Total Screened Spend:").font = FONT_BOLD
    c_tot = ws_out.cell(row=4, column=3, value=t1.get("total_spend", 0.0))
    c_tot.font = FONT_INPUT
    c_tot.number_format = FMT_CURRENCY

    _style_header_row(
        ws_out,
        6,
        [
            "Rank",
            "Entity / Vendor / Provider",
            "Total Spend",
            "Tx Count",
            "Avg Tx Size",
            "Ratio to Peer Median",
            "Share of Total Spend",
            "Robust Z-Score",
            "Max YoY Surge (x)",
            "Flag Status & Reason",
        ],
    )

    outliers = t1.get("outliers", [])
    start_row = 7
    if outliers:
        end_row = start_row + len(outliers) - 1
        for i, rec in enumerate(outliers):
            r = start_row + i
            c_rank = ws_out.cell(row=r, column=1, value=f"=RANK(C{r},$C${start_row}:$C${end_row})")
            c_rank.font = FONT_FORMULA
            c_rank.number_format = FMT_INT

            ws_out.cell(row=r, column=2, value=rec["entity"]).font = FONT_TEXT

            c_amt = ws_out.cell(row=r, column=3, value=rec["total_amount"])
            c_amt.font = FONT_INPUT
            c_amt.number_format = FMT_CURRENCY

            c_cnt = ws_out.cell(row=r, column=4, value=rec["tx_count"])
            c_cnt.font = FONT_INPUT
            c_cnt.number_format = FMT_INT

            c_avg = ws_out.cell(row=r, column=5, value=f"=IF(D{r}>0,C{r}/D{r},0)")
            c_avg.font = FONT_FORMULA
            c_avg.number_format = FMT_CURRENCY

            c_rat = ws_out.cell(row=r, column=6, value=f"=IF($C$3>0,C{r}/$C$3,0)")
            c_rat.font = FONT_FORMULA
            c_rat.number_format = FMT_DEC2

            c_shr = ws_out.cell(row=r, column=7, value=f"=IF($C$4>0,C{r}/$C$4,0)")
            c_shr.font = FONT_FORMULA
            c_shr.number_format = FMT_PCT

            c_z = ws_out.cell(row=r, column=8, value=rec["robust_z"])
            c_z.font = FONT_INPUT
            c_z.number_format = FMT_DEC2

            c_sg = ws_out.cell(row=r, column=9, value=rec["max_surge_multiple"])
            c_sg.font = FONT_INPUT
            c_sg.number_format = FMT_DEC2

            c_rsn = ws_out.cell(row=r, column=10, value=rec["reason"])
            c_rsn.font = FONT_BOLD if rec["flagged"] else FONT_TEXT
            c_rsn.alignment = Alignment(wrap_text=True)

            for cc in range(1, 11):
                cell = ws_out.cell(row=r, column=cc)
                cell.border = CELL_BORDER
                if rec["flagged"] and cc == 10:
                    cell.fill = AMBER_FILL
                elif i % 2 == 1:
                    cell.fill = ZEBRA_FILL

        tot_r = end_row + 1
        ws_out.cell(row=tot_r, column=2, value="SHOWN ENTITIES TOTAL / MEDIAN").font = FONT_BOLD
        c_s1 = ws_out.cell(row=tot_r, column=3, value=f"=SUM(C{start_row}:C{end_row})")
        c_s1.font = FONT_FORMULA_BOLD
        c_s1.number_format = FMT_CURRENCY
        c_s2 = ws_out.cell(row=tot_r, column=4, value=f"=SUM(D{start_row}:D{end_row})")
        c_s2.font = FONT_FORMULA_BOLD
        c_s2.number_format = FMT_INT
        c_s3 = ws_out.cell(row=tot_r, column=5, value=f"=IF(D{tot_r}>0,C{tot_r}/D{tot_r},0)")
        c_s3.font = FONT_FORMULA_BOLD
        c_s3.number_format = FMT_CURRENCY
        c_s4 = ws_out.cell(row=tot_r, column=6, value=f"=MEDIAN(F{start_row}:F{end_row})")
        c_s4.font = FONT_FORMULA_BOLD
        c_s4.number_format = FMT_DEC2
        c_s5 = ws_out.cell(row=tot_r, column=7, value=f"=SUM(G{start_row}:G{end_row})")
        c_s5.font = FONT_FORMULA_BOLD
        c_s5.number_format = FMT_PCT
        for cc in range(1, 11):
            ws_out.cell(row=tot_r, column=cc).border = TOTAL_BORDER
    else:
        ws_out.merge_cells("A7:J7")
        c_empty = ws_out.cell(
            row=7,
            column=1,
            value="No outlier entities computed (test held back for insufficient sample size or no positive spending rows).",
        )
        c_empty.font = FONT_TEXT
        c_empty.fill = GRAY_FILL

    # =========================================================================
    # TAB 4: Benford & Integrity
    # =========================================================================
    ws_ben = wb.create_sheet("Benford & Integrity")
    _add_banner(
        ws_ben,
        "BENFORD'S LAW FIRST-DIGIT & SYNTHETIC-PATTERN INTEGRITY SCREEN",
        f"Subject: {subject} | Status: {t2['status']} | All Benford percentages, MAD, and Chi-Square are live formulas.",
        7,
    )
    ws_ben.freeze_panes = "A6"

    ws_ben.cell(row=4, column=1, value="SECTION A: BENFORD'S LAW FIRST-DIGIT CONFORMITY TABLE").font = FONT_SECTION
    _style_header_row(
        ws_ben,
        5,
        ["Leading Digit", "Observed Count", "Observed %", "Benford Expected %", "Expected Count", "Abs Deviation", "Chi-Sq Component"],
    )

    ben_table = t2.get("table", [])
    for i, row_d in enumerate(ben_table):
        r = 6 + i
        ws_ben.cell(row=r, column=1, value=row_d["digit"]).font = FONT_INPUT
        ws_ben.cell(row=r, column=1).number_format = FMT_INT

        c_obs = ws_ben.cell(row=r, column=2, value=row_d["observed_count"])
        c_obs.font = FONT_INPUT
        c_obs.number_format = FMT_INT

        c_opct = ws_ben.cell(row=r, column=3, value=f"=IF($B$15>0,B{r}/$B$15,0)")
        c_opct.font = FONT_FORMULA
        c_opct.number_format = FMT_PCT

        c_epct = ws_ben.cell(row=r, column=4, value=f"=LOG10(1+1/A{r})")
        c_epct.font = FONT_FORMULA
        c_epct.number_format = FMT_PCT

        c_ecnt = ws_ben.cell(row=r, column=5, value=f"=D{r}*$B$15")
        c_ecnt.font = FONT_FORMULA
        c_ecnt.number_format = FMT_DEC2

        c_abs = ws_ben.cell(row=r, column=6, value=f"=ABS(C{r}-D{r})")
        c_abs.font = FONT_FORMULA
        c_abs.number_format = FMT_DEC4

        c_chi = ws_ben.cell(row=r, column=7, value=f"=IF(E{r}>0,(B{r}-E{r})^2/E{r},0)")
        c_chi.font = FONT_FORMULA
        c_chi.number_format = FMT_DEC2

        for cc in range(1, 8):
            ws_ben.cell(row=r, column=cc).border = CELL_BORDER
            if i % 2 == 1:
                ws_ben.cell(row=r, column=cc).fill = ZEBRA_FILL

    ws_ben.cell(row=15, column=1, value="TOTAL / MAD").font = FONT_BOLD
    ws_ben.cell(row=15, column=2, value="=SUM(B6:B14)").number_format = FMT_INT
    ws_ben.cell(row=15, column=3, value="=SUM(C6:C14)").number_format = FMT_PCT
    ws_ben.cell(row=15, column=4, value="=SUM(D6:D14)").number_format = FMT_PCT
    ws_ben.cell(row=15, column=5, value="=SUM(E6:E14)").number_format = FMT_DEC2
    ws_ben.cell(row=15, column=6, value="=AVERAGE(F6:F14)").number_format = FMT_DEC4
    ws_ben.cell(row=15, column=7, value="=SUM(G6:G14)").number_format = FMT_DEC2
    for cc in range(1, 8):
        ws_ben.cell(row=15, column=cc).font = FONT_FORMULA_BOLD
        ws_ben.cell(row=15, column=cc).border = TOTAL_BORDER

    ws_ben.merge_cells("A17:G17")
    c_bg = ws_ben.cell(
        row=17,
        column=1,
        value='=IF(B15<100,"GUARDRAIL: HELD BACK (N < 100 positive amounts — Benford test suppressed to avoid false positives)",IF(F15>0.015,"NONCONFORMING (MAD > 0.015): Statistical Flag for review",IF(F15>0.012,"MARGINAL CONFORMITY (0.012 < MAD <= 0.015)","CONFORMING (MAD <= 0.012)")))',
    )
    c_bg.font = FONT_FORMULA_BOLD
    c_bg.fill = _status_fill(t2["status"])
    for cc in range(1, 8):
        ws_ben.cell(row=17, column=cc).fill = _status_fill(t2["status"])
        ws_ben.cell(row=17, column=cc).border = CELL_BORDER

    ws_ben.cell(row=19, column=1, value="SECTION B: SYNTHETIC-PATTERN & FABRICATED-DATA INTEGRITY METRICS").font = FONT_SECTION
    _style_header_row(ws_ben, 20, ["Integrity Metric", "Observed Value", "Threshold / Guardrail", "Status / Notes", "", "", ""])
    ws_ben.merge_cells("D20:G20")
    m4 = t4.get("metrics", {})
    syn_rows = [
        ("Amount Coefficient of Variation (CV)", m4.get("cv", "HELD BACK"), "Flag if CV < 0.05 (N >= 30)", t4["status"]),
        ("Top Non-Zero Trailing Cent Share", m4.get("top_cent_share", "HELD BACK"), "Flag if >= 35% (N >= 20 non-integer)", f"Top cent: .{m4.get('top_cent_val'):02d}" if m4.get("top_cent_val") is not None else "N/A"),
        ("Weekend Transaction Share", m4.get("weekend_rate", "N/A") if m4.get("weekend_rate") is not None else "N/A", "Flag if >= 25% (N >= 30 dated rows)", f"{m4.get('weekend_count', 0)} of {m4.get('dated_count', 0)} dated rows"),
        ("Integer Last-Digit Chi-Square p-value", m4.get("last_digit_p", "N/A") if m4.get("last_digit_p") is not None else "N/A", "Flag if p < 0.001 (N >= 50 non-round)", "Tests digit uniformity 0–9"),
    ]
    for i, (lbl, val, thr, note) in enumerate(syn_rows):
        r = 21 + i
        ws_ben.cell(row=r, column=1, value=lbl).font = FONT_BOLD
        c_v = ws_ben.cell(row=r, column=2, value=val)
        c_v.font = FONT_INPUT if isinstance(val, (int, float)) else FONT_TEXT
        if isinstance(val, float) and "Share" in lbl:
            c_v.number_format = FMT_PCT
        elif isinstance(val, float):
            c_v.number_format = FMT_DEC4
        ws_ben.cell(row=r, column=3, value=thr).font = FONT_TEXT
        ws_ben.merge_cells(start_row=r, start_column=4, end_row=r, end_column=7)
        ws_ben.cell(row=r, column=4, value=note).font = FONT_TEXT
        for cc in range(1, 8):
            ws_ben.cell(row=r, column=cc).border = CELL_BORDER

    # =========================================================================
    # TAB 5: Threshold & Duplicates
    # =========================================================================
    ws_td = wb.create_sheet("Threshold & Duplicates")
    _add_banner(
        ws_td,
        "THRESHOLD-SPLITTING & DUPLICATE PAYMENT CANDIDATES",
        f"Subject: {subject} | Status: {t3['status']}",
        7,
    )
    ws_td.freeze_panes = "A6"

    ws_td.cell(row=4, column=1, value="SECTION A: PROCUREMENT THRESHOLD CLUSTERING").font = FONT_SECTION
    _style_header_row(
        ws_td,
        5,
        ["Threshold", "Near-Below Band (90–100%)", "Near-Below Count", "Just-Above Count (100–110%)", "Below / Above Ratio", "Near-Below Dollar Volume", "Review Flag"],
    )

    t_rows = t3.get("threshold_rows", [])
    if t_rows:
        for i, tr in enumerate(t_rows):
            r = 6 + i
            c1 = ws_td.cell(row=r, column=1, value=tr["threshold"])
            c1.font = FONT_INPUT
            c1.number_format = FMT_CURRENCY
            ws_td.cell(row=r, column=2, value=tr["near_below_band"]).font = FONT_TEXT
            c3 = ws_td.cell(row=r, column=3, value=tr["near_below_count"])
            c3.font = FONT_INPUT
            c3.number_format = FMT_INT
            c4 = ws_td.cell(row=r, column=4, value=tr["just_above_count"])
            c4.font = FONT_INPUT
            c4.number_format = FMT_INT
            c5 = ws_td.cell(row=r, column=5, value=f"=IF(D{r}>0,C{r}/D{r},C{r})")
            c5.font = FONT_FORMULA
            c5.number_format = FMT_DEC2
            c6 = ws_td.cell(row=r, column=6, value=tr["near_below_volume"])
            c6.font = FONT_INPUT
            c6.number_format = FMT_CURRENCY
            c7 = ws_td.cell(row=r, column=7, value=f'=IF(AND(C{r}>=5,E{r}>=3),"ELEVATED CLUSTERING","BASELINE")')
            c7.font = FONT_FORMULA_BOLD
            for cc in range(1, 8):
                ws_td.cell(row=r, column=cc).border = CELL_BORDER

        tot_tr = 6 + len(t_rows)
        ws_td.cell(row=tot_tr, column=1, value="TOTAL").font = FONT_BOLD
        ws_td.cell(row=tot_tr, column=3, value=f"=SUM(C6:C{tot_tr-1})").number_format = FMT_INT
        ws_td.cell(row=tot_tr, column=4, value=f"=SUM(D6:D{tot_tr-1})").number_format = FMT_INT
        ws_td.cell(row=tot_tr, column=5, value=f"=IF(D{tot_tr}>0,C{tot_tr}/D{tot_tr},C{tot_tr})").number_format = FMT_DEC2
        ws_td.cell(row=tot_tr, column=6, value=f"=SUM(F6:F{tot_tr-1})").number_format = FMT_CURRENCY
        for cc in range(1, 8):
            ws_td.cell(row=tot_tr, column=cc).font = FONT_FORMULA_BOLD
            ws_td.cell(row=tot_tr, column=cc).border = TOTAL_BORDER
        dup_start_hdr = tot_tr + 2
    else:
        ws_td.merge_cells("A6:G6")
        ws_td.cell(row=6, column=1, value="Held back — insufficient sample size for threshold analysis.").fill = GRAY_FILL
        dup_start_hdr = 8

    ws_td.cell(row=dup_start_hdr, column=1, value="SECTION B: EXACT DUPLICATE CANDIDATE GROUPS").font = FONT_SECTION
    _style_header_row(
        ws_td,
        dup_start_hdr + 1,
        ["Entity", "Date", "Unit Amount", "Occurrences", "Potential Duplicate Exposure", "Sample Record IDs", "Input Rows"],
    )
    dups = t3.get("duplicates", [])
    d_start = dup_start_hdr + 2
    if dups:
        for i, d in enumerate(dups):
            r = d_start + i
            ws_td.cell(row=r, column=1, value=d["entity"]).font = FONT_TEXT
            ws_td.cell(row=r, column=2, value=d["date"]).font = FONT_TEXT
            c3 = ws_td.cell(row=r, column=3, value=d["amount"])
            c3.font = FONT_INPUT
            c3.number_format = FMT_CURRENCY
            c4 = ws_td.cell(row=r, column=4, value=d["occurrences"])
            c4.font = FONT_INPUT
            c4.number_format = FMT_INT
            c5 = ws_td.cell(row=r, column=5, value=f"=C{r}*(D{r}-1)")
            c5.font = FONT_FORMULA
            c5.number_format = FMT_CURRENCY
            ws_td.cell(row=r, column=6, value=d["record_ids"]).font = FONT_TEXT
            ws_td.cell(row=r, column=7, value=d["row_nums"]).font = FONT_TEXT
            for cc in range(1, 8):
                ws_td.cell(row=r, column=cc).border = CELL_BORDER
        d_tot = d_start + len(dups)
        ws_td.cell(row=d_tot, column=1, value="TOTAL DUPLICATE EXPOSURE").font = FONT_BOLD
        ws_td.cell(row=d_tot, column=4, value=f"=SUM(D{d_start}:D{d_tot-1})").number_format = FMT_INT
        ws_td.cell(row=d_tot, column=5, value=f"=SUM(E{d_start}:E{d_tot-1})").number_format = FMT_CURRENCY
        for cc in range(1, 8):
            ws_td.cell(row=d_tot, column=cc).font = FONT_FORMULA_BOLD
            ws_td.cell(row=d_tot, column=cc).border = TOTAL_BORDER
    else:
        ws_td.merge_cells(start_row=d_start, start_column=1, end_row=d_start, end_column=7)
        ws_td.cell(row=d_start, column=1, value="No exact duplicate payment candidates detected.").font = FONT_TEXT

    # =========================================================================
    # TAB 6: Entity & Source Index
    # =========================================================================
    ws_src = wb.create_sheet("Entity & Source Index")
    _add_banner(
        ws_src,
        "PUBLIC SOURCE INDEX & ENTITY CROSS-CHECK LOG",
        f"Subject: {subject} | Every public dataset, registry, or file checked in this run.",
        5,
    )
    ws_src.freeze_panes = "A5"
    _style_header_row(ws_src, 4, ["Source Name", "URL / Record Reference", "Date Accessed", "Records Checked", "Status"])

    srcs = result.get("sources_index", [])
    for i, s in enumerate(srcs, start=5):
        ws_src.cell(row=i, column=1, value=s["source_name"]).font = FONT_BOLD
        ws_src.cell(row=i, column=2, value=s["reference"]).font = FONT_TEXT
        ws_src.cell(row=i, column=3, value=s["date_accessed"]).font = FONT_TEXT
        c4 = ws_src.cell(row=i, column=4, value=int(s.get("records", 0)))
        c4.font = FONT_INPUT
        c4.number_format = FMT_INT
        ws_src.cell(row=i, column=5, value=s["status"]).font = FONT_TEXT
        for cc in range(1, 6):
            ws_src.cell(row=i, column=cc).border = CELL_BORDER
    s_tot = 5 + len(srcs)
    ws_src.cell(row=s_tot, column=1, value="TOTAL SOURCES / RECORDS").font = FONT_BOLD
    ws_src.cell(row=s_tot, column=4, value=f"=SUM(D5:D{s_tot-1})").number_format = FMT_INT
    for cc in range(1, 6):
        ws_src.cell(row=s_tot, column=cc).font = FONT_FORMULA_BOLD
        ws_src.cell(row=s_tot, column=cc).border = TOTAL_BORDER

    # =========================================================================
    # TAB 7: Evidence Ledger
    # =========================================================================
    ws_ev = wb.create_sheet("Evidence Ledger")
    _add_banner(
        ws_ev,
        "CLAIM-BY-CLAIM EVIDENCE LEDGER",
        f"Subject: {subject} | Every statistical flag and public-records lead tied to its exact source.",
        6,
    )
    ws_ev.freeze_panes = "A5"
    _style_header_row(ws_ev, 4, ["Flag ID", "Severity", "Category", "Quantitative Finding / Lead", "Exact Source / Record Reference", "Framing Label"])

    ledger = result.get("evidence_ledger", [])
    if ledger:
        for i, item in enumerate(ledger, start=5):
            ws_ev.cell(row=i, column=1, value=item["flag_id"]).font = FONT_BOLD
            c_sev = ws_ev.cell(row=i, column=2, value=item["severity"])
            c_sev.font = FONT_BOLD
            c_sev.fill = _status_fill(item["severity"])
            ws_ev.cell(row=i, column=3, value=item["category"]).font = FONT_TEXT
            c_clm = ws_ev.cell(row=i, column=4, value=item["claim"])
            c_clm.font = FONT_TEXT
            c_clm.alignment = Alignment(wrap_text=True, vertical="top")
            c_ref = ws_ev.cell(row=i, column=5, value=item["evidence_ref"])
            c_ref.font = FONT_TEXT
            c_ref.alignment = Alignment(wrap_text=True, vertical="top")
            ws_ev.cell(row=i, column=6, value=item["label"]).font = FONT_BOLD
            for cc in range(1, 7):
                ws_ev.cell(row=i, column=cc).border = CELL_BORDER
            ws_ev.row_dimensions[i].height = 36
    else:
        ws_ev.merge_cells("A5:F5")
        ws_ev.cell(row=5, column=1, value="No statistical flags or public-records leads raised in this screening run.").font = FONT_TEXT
        ws_ev.cell(row=5, column=1).fill = GREEN_FILL

    # =========================================================================
    # TAB 8: Methodology & Guardrails
    # =========================================================================
    ws_meth = wb.create_sheet("Methodology & Guardrails")
    _add_banner(
        ws_meth,
        "METHODOLOGY, MINIMUM-SAMPLE GUARDRAILS & CONSERVATIVE FRAMING",
        "Clean-room public-domain forensic screening standards.",
        4,
    )
    ws_meth.freeze_panes = "A5"
    _style_header_row(ws_meth, 4, ["Module", "Statistical Method", "Minimum-N Guardrail", "Conservative Interpretation"])

    meth_rows = [
        (
            "1. Peer & Concentration Screen",
            "Robust z-score (MAD/IQR scaled) vs. peer median entity spend; top-entity share; YoY period surge (>=3x).",
            "N >= 20 positive rows AND >= 5 distinct entities.",
            "High spend or concentration can reflect legitimate sole-source contracts or market scale; verify scope and deliverables.",
        ),
        (
            "2. Benford's Law First-Digit Test",
            "Observed vs. log10(1 + 1/d) expected proportions; Nigrini MAD (>0.015 nonconforming) & Chi-Square (df=8).",
            "N >= 100 positive non-zero amounts.",
            "Fixed fee schedules, capped grants, or narrow price bands naturally deviate from Benford; treat as a triage signal only.",
        ),
        (
            "3. Threshold-Splitting & Duplicates",
            "Clusters in [90%, 100%) below $10k/$25k/$50k/$100k/$250k; exact (entity, amount, date) duplicates; round-$1k rate.",
            "N >= 20 positive amounts.",
            "Duplicate rows can reflect recurring monthly retainers or batch export artifacts; verify underlying invoices via FOIA.",
        ),
        (
            "4. Synthetic-Pattern Screen",
            "Coefficient of variation (CV), integer last-digit chi-square, repeated non-zero trailing cents, weekend billing rate.",
            "N >= 30 positive amounts (N >= 30 dated rows for weekend test).",
            "Automated ACH posting dates or standardized contract rates can create regularity without fabrication.",
        ),
        (
            "5. Entity & Affiliation Cross-Check",
            "Cross-checks SAM.gov exclusions, HHS-OIG LEIE, USAspending awards, NPPES, IRS 990s, and corporate registries.",
            "Requires structured public-records entity JSON.",
            "Shared addresses (e.g., registered agents or executive suites) are supporting context, not standalone proof of affiliation.",
        ),
        (
            "Mandatory Legal & Ethical Notice",
            result["disclaimer"],
            "Applies to 100% of outputs.",
            "Never publish accusations of criminal conduct; verify primary records and consult qualified counsel before acting.",
        ),
    ]
    for i, (m1, m2, m3, m4) in enumerate(meth_rows, start=5):
        for cc, val in enumerate((m1, m2, m3, m4), start=1):
            c = ws_meth.cell(row=i, column=cc, value=val)
            c.font = FONT_BOLD if cc == 1 else FONT_TEXT
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = CELL_BORDER
            if i == 10:
                c.fill = RED_FILL
        ws_meth.row_dimensions[i].height = 42

    for ws in wb.worksheets:
        _autofit_columns(ws)

    wb.save(out_path)
    return out_path
