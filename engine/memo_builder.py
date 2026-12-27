"""Source-cited Findings Memo (.md and .docx) + targeted FOIA / Public Records Request draft."""

from __future__ import annotations

from typing import Any, Dict, List

from docx import Document
from docx.shared import Inches, Pt, RGBColor


def _build_foia_draft(result: Dict[str, Any]) -> str:
    subject = result["subject"]
    counts = result["counts"]
    ledger = result.get("evidence_ledger", [])

    mapping = {
        "Threshold-Splitting Cluster": "Purchase orders, requisition approvals, and competitive-bid waiver memos for the transactions identified in this request.",
        "Duplicate Payment Candidates": "Itemized accounts-payable check or ACH register, invoice copies, and credit-memo or void logs for the transactions identified in this request.",
        "Period-over-Period Surge": "Executed contracts, amendments, change orders, and deliverable or inspection sign-offs for the payments identified in this request.",
        "Spend Concentration": "Executed contracts, amendments, change orders, and deliverable or inspection sign-offs for the payments identified in this request.",
        "Shared-Address Entity Cluster": "Standard vendor conflict-of-interest disclosure forms and subcontractor lists for the vendors identified in this request.",
        "Shared-Officer Network": "Standard vendor conflict-of-interest disclosure forms and subcontractor lists for the vendors identified in this request.",
    }
    requests = [
        "Itemized disbursement register showing invoice numbers, approval dates, payment dates, purchase order numbers, and line-item descriptions."
    ]
    for item in ledger:
        request = mapping.get(item["category"])
        if request and request not in requests:
            requests.append(request)
    for fallback in (
        "Executed contracts, amendments, and change orders associated with the payments.",
        "Procurement approvals and deliverable or inspection sign-offs associated with the payments.",
    ):
        if len(requests) >= 2:
            break
        requests.append(fallback)

    refs = []
    for item in ledger[:4]:
        ref = str(item.get("evidence_ref", "")).split(" | ")[0].strip()
        if ref and ref not in refs:
            refs.append(ref)
    reference_note = ""
    if refs:
        reference_note = (
            "\nReviewer note: Use these screening references to narrow the request to specific vendors, records, and dates, "
            "then remove this note: " + "; ".join(refs) + "\n"
        )
    items_block = "\n".join(f"{i}. {request}" for i, request in enumerate(requests[:4], 1))

    return f"""**DRAFT — FOR REVIEW ONLY. DO NOT SEND BEFORE THE REQUESTER APPROVES THE EXACT TEXT, RECIPIENT, AND FEES.**

Reviewer note: Complete every bracketed placeholder and narrow the scope before sending. Remove all reviewer notes from the final request.
{reference_note}
To: [Records Custodian / Agency / Municipality / State Department Name]
Submission channel: [Official email address or portal]
Date: {result['generated_at'][:10]}
Subject: Records Request — [Specific Vendor, Recipient, or Program; screening subject: {subject}]

Dear Records Custodian:

Under [REQUESTER TO CHOOSE: federal Freedom of Information Act, 5 U.S.C. § 552, OR the applicable state or local public-records law and its citation], I request copies of the following existing records related to [Specific Vendor, Recipient, or Program] for [REQUESTER TO CONFIRM DATE RANGE; screened data covers {counts['date_min']} to {counts['date_max']}]:

{items_block}

Records to which this request is limited: [REQUESTER TO INSERT SPECIFIC RECORD IDENTIFIERS OR REMOVE THIS LINE]

**Format:** Please deliver responsive records electronically by email or portal, as PDF for documents and native CSV or XLSX for data where available.

**Fees:** My fee limit is [REQUESTER TO ENTER FEE LIMIT, OR ENTER ZERO IF NO FEES ARE AUTHORIZED]. If estimated fees will exceed this limit, please send me an itemized estimate and wait for my approval before incurring additional charges. [Adjust this fee language to any estimate rule required by the applicable jurisdiction.]

**Redactions:** If any portion is exempt from disclosure, please redact only that portion (such as personal Social Security numbers, bank account numbers, or protected health information) and release all remaining segregable non-exempt portions.

Thank you for your assistance. Please acknowledge receipt and advise of the applicable response timeline.

Sincerely,
[Requester Name]
[Email / Contact Information]"""


def build_markdown_memo(result: Dict[str, Any], out_path: str) -> str:
    subject = result["subject"]
    counts = result["counts"]
    tests = result["tests"]
    ledger = result.get("evidence_ledger", [])
    sources = result.get("sources_index", [])

    lines: List[str] = [
        f"# Public-Records Integrity Findings Memo: {subject}",
        "",
        f"> **MANDATORY NOTICE:** {result['disclaimer']}",
        "",
        "## Executive Summary (Shareable Snapshot)",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| **Subject** | {subject} |",
        f"| **Overall Flag Tier** | **{result['overall_tier']}** |",
        f"| **Records Screened** | {counts['total_rows']:,} rows ({counts['positive_rows']:,} positive amounts) |",
        f"| **Distinct Entities** | {counts['distinct_entities']:,} |",
        f"| **Total Screened Spend** | ${counts['total_spend']:,.2f} |",
        f"| **Date Coverage** | {counts['date_min']} to {counts['date_max']} |",
        f"| **Test Scorecard** | {counts['tests_high']} HIGH / {counts['tests_medium']} MEDIUM / {counts['tests_clear']} CLEAR / {counts['tests_held_back']} HELD BACK |",
        f"| **Total Cited Flags & Leads** | {counts['total_flags']} |",
        "",
    ]

    if ledger:
        lines.append("### Top Statistical Flags & Public-Records Leads")
        lines.append("")
        for item in ledger[:6]:
            lines.append(
                f"- **{item['flag_id']} [{item['severity']} — {item['label']}] ({item['category']}):** "
                f"{item['claim']} *(Source: {item['evidence_ref']})*"
            )
        lines.append("")
    else:
        lines.append("### Top Findings")
        lines.append("")
        lines.append("- No elevated statistical flags or public-records leads were triggered under the configured thresholds.")
        lines.append("")

    lines.append("## Signal-by-Signal Scorecard")
    lines.append("")
    lines.append("| Test | Sample N | Status | Observed Metric | Summary |")
    lines.append("|---|---:|---|---|---|")
    for t in tests:
        lines.append(
            f"| {t['test_name']} | {t['sample_n']:,} | **{t['status']}** | {t['observed_metric']} | {t['summary']} |"
        )
    lines.append("")

    lines.append("## Verified Public Sources & Record Index")
    lines.append("")
    lines.append("| Source | Reference / URL | Date Accessed | Records | Status |")
    lines.append("|---|---|---|---:|---|")
    for s in sources:
        ref = s["reference"]
        lines.append(
            f"| {s['source_name']} | {ref} | {s['date_accessed']} | {int(s.get('records', 0)):,} | {s['status']} |"
        )
    lines.append("")

    lines.append("## Data Gaps & Recommended Next Verification Steps")
    lines.append("")
    held = [t for t in tests if t["severity"] == "HELD_BACK"]
    if held:
        for t in held:
            lines.append(f"- **{t['test_name']} was held back:** {t['summary']}")
    else:
        lines.append("- All 5 core screening modules met minimum-sample thresholds.")
    lines.append("- Pull underlying invoices, purchase orders, and competitive-bid waivers to confirm whether flagged statistical patterns have legitimate operational explanations.")
    lines.append("- Cross-verify entity officers, registered agents, and SAM.gov / HHS-OIG LEIE exclusion status directly on official government portals prior to any publication.")
    lines.append("")

    lines.append("## Targeted FOIA / State Public Records Request Draft")
    lines.append("")
    lines.append(_build_foia_draft(result))
    lines.append("")
    lines.append("---")
    lines.append(f"*{result['disclaimer']}*")

    md_text = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md_text)
    return out_path


def build_docx_memo(result: Dict[str, Any], out_path: str) -> str:
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    title = doc.add_heading(f"Public-Records Integrity Findings Memo: {result['subject']}", level=0)
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p_disc = doc.add_paragraph()
    r_disc = p_disc.add_run("MANDATORY NOTICE: " + result["disclaimer"])
    r_disc.italic = True
    r_disc.font.size = Pt(9.5)
    r_disc.font.color.rgb = RGBColor(0x7B, 0x24, 0x1C)

    doc.add_heading("Executive Summary", level=1)
    counts = result["counts"]
    exec_rows = [
        ("Subject", result["subject"]),
        ("Overall Flag Tier", result["overall_tier"]),
        ("Records Screened", f"{counts['total_rows']:,} total ({counts['positive_rows']:,} positive)"),
        ("Distinct Entities", f"{counts['distinct_entities']:,}"),
        ("Total Screened Spend", f"${counts['total_spend']:,.2f}"),
        ("Date Coverage", f"{counts['date_min']} to {counts['date_max']}"),
        (
            "Signal Scorecard",
            f"{counts['tests_high']} HIGH | {counts['tests_medium']} MEDIUM | {counts['tests_clear']} CLEAR | {counts['tests_held_back']} HELD BACK",
        ),
    ]
    tbl = doc.add_table(rows=len(exec_rows), cols=2)
    tbl.style = "Light Grid Accent 1"
    for i, (k, v) in enumerate(exec_rows):
        tbl.cell(i, 0).text = k
        tbl.cell(i, 1).text = str(v)

    doc.add_heading("Cited Statistical Flags & Public-Records Leads", level=1)
    ledger = result.get("evidence_ledger", [])
    if ledger:
        for item in ledger:
            p = doc.add_paragraph(style="List Bullet")
            r1 = p.add_run(f"{item['flag_id']} [{item['severity']} — {item['label']}] ({item['category']}): ")
            r1.bold = True
            p.add_run(f"{item['claim']} (Source: {item['evidence_ref']})")
    else:
        doc.add_paragraph("No elevated statistical flags or public-records leads were triggered in this run.")

    doc.add_heading("Signal-by-Signal Scorecard", level=1)
    t_tbl = doc.add_table(rows=len(result["tests"]) + 1, cols=4)
    t_tbl.style = "Light Grid Accent 1"
    for ci, h in enumerate(["Screening Test", "Sample N", "Status", "Observed Metric"]):
        t_tbl.cell(0, ci).text = h
    for ri, t in enumerate(result["tests"], start=1):
        t_tbl.cell(ri, 0).text = t["test_name"]
        t_tbl.cell(ri, 1).text = f"{t['sample_n']:,}"
        t_tbl.cell(ri, 2).text = t["status"]
        t_tbl.cell(ri, 3).text = t["observed_metric"]

    doc.add_heading("Targeted FOIA / Public Records Request Draft", level=1)
    for para_line in _build_foia_draft(result).split("\n"):
        if para_line.strip():
            doc.add_paragraph(para_line)

    p_end = doc.add_paragraph()
    r_end = p_end.add_run(result["disclaimer"])
    r_end.italic = True
    r_end.font.size = Pt(9)

    doc.save(out_path)
    return out_path
