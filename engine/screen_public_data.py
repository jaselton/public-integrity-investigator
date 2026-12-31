#!/usr/bin/env python3
"""CLI tool for the Public-Records Fraud & Program Integrity Investigator."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from analytics import compile_investigation, load_spending_table, slugify
from excel_builder import build_evidence_workbook
from memo_builder import build_docx_memo, build_markdown_memo


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Screen public spending/billing tables and entity lookups into an institutional evidence workbook and source-cited memo."
    )
    parser.add_argument("--input", dest="input_path", default=None, help="Path to CSV or XLSX public spending/billing table.")
    parser.add_argument("--entity-json", dest="entity_json", default=None, help="Path to structured public-records entity lookup JSON.")
    parser.add_argument("--outdir", required=True, help="Output directory for deliverables.")
    parser.add_argument("--subject", required=True, help="Investigation subject name.")
    parser.add_argument("--review-organizations", action="store_true",
                        help="Write a separate offline name review for a public CSV (optional dependencies)")
    args = parser.parse_args()
    if args.review_organizations and not (args.input_path or "").lower().endswith(".csv"):
        parser.error("--review-organizations requires a CSV input")

    if not args.input_path and not args.entity_json:
        parser.error("Provide at least one of --input or --entity-json.")

    os.makedirs(args.outdir, exist_ok=True)
    slug = slugify(args.subject)

    df, col_mapping = (None, None)
    if args.input_path:
        df, col_mapping = load_spending_table(args.input_path)

    entity_data = None
    if args.entity_json:
        with open(args.entity_json, "r", encoding="utf-8") as f:
            entity_data = json.load(f)

    result = compile_investigation(
        subject=args.subject,
        df=df,
        col_mapping=col_mapping,
        entity_data=entity_data,
        input_path=args.input_path,
    )

    xlsx_path = os.path.join(args.outdir, f"{slug}_evidence_workbook.xlsx")
    md_path = os.path.join(args.outdir, f"{slug}_lead_memo.md")
    docx_path = os.path.join(args.outdir, f"{slug}_lead_memo.docx")
    json_path = os.path.join(args.outdir, f"{slug}_summary.json")

    if args.review_organizations:
        import csv
        review_path = Path(args.outdir) / f"{slug}_organization_review.json"
        try:
            from review_organizations import write_review
            write_review(Path(args.input_path), review_path, col_mapping["entity"], col_mapping["record_id"])
        except ImportError:
            parser.error("Install requirements-review.txt for organization review")
        except (ValueError, OSError, csv.Error) as exc:
            parser.error(str(exc))
        print(f"[OK] Separate organization review: {review_path}")

    build_evidence_workbook(result, xlsx_path)
    build_markdown_memo(result, md_path)
    build_docx_memo(result, docx_path)

    result["deliverables"] = {
        "excel_workbook": xlsx_path,
        "markdown_memo": md_path,
        "docx_memo": docx_path,
        "json_summary": json_path,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(f"[OK] Subject: {args.subject}")
    print(f"[OK] Overall Tier: {result['overall_tier']}")
    print(
        f"[OK] Scorecard: {result['counts']['tests_high']} HIGH | "
        f"{result['counts']['tests_medium']} MEDIUM | "
        f"{result['counts']['tests_clear']} CLEAR | "
        f"{result['counts']['tests_held_back']} HELD BACK"
    )
    print(f"[OK] Workbook: {xlsx_path}")
    print(f"[OK] Memo MD:  {md_path}")
    print(f"[OK] Memo DOCX:{docx_path}")
    print(f"[OK] Summary:  {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
