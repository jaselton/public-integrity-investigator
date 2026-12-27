#!/usr/bin/env python3
"""Benchmark validation & LibreOffice live-formula verification suite."""

from __future__ import annotations

import csv
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
ENGINE_CLI = ROOT / "engine" / "screen_public_data.py"
OUT_ROOT = ROOT / "sample_outputs" / "validation"
ERROR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def _weekday_date(rng: random.Random, year: int) -> str:
    start = date(year, 1, 2)
    for _ in range(30):
        d = start + timedelta(days=rng.randint(0, 355))
        if d.weekday() < 5:
            return d.isoformat()
    return f"{year}-06-15"


def _benford_amount(rng: random.Random, lo_exp: float = 2.6, hi_exp: float = 4.6) -> float:
    # Log-uniform over 2 orders of magnitude naturally conforms to Benford's Law
    val = 10 ** rng.uniform(lo_exp, hi_exp)
    return round(val, 2)


def generate_case1_anomalous(work_dir: Path) -> tuple[Path, Path]:
    """Synthetic municipal procurement table with split-purchases (<$25k), duplicates, and 6x surge."""
    rng = random.Random(202601)
    csv_path = work_dir / "case1_municipal_procurement.csv"
    ent_path = work_dir / "case1_entity_lookup.json"

    vendors = [f"Regional Vendor {i:02d} Inc" for i in range(1, 15)]
    rows = []
    rec_id = 1000

    # Baseline transactions across 14 normal vendors in 2024 and 2025
    for year in (2024, 2025):
        for v in vendors:
            for _ in range(4):
                rec_id += 1
                amt = _benford_amount(rng, 2.8, 4.1)
                # Avoid accidental $25k near-threshold clustering for clean peers
                if 22000 <= amt < 25000:
                    amt = 18450.37
                rows.append(
                    {
                        "record_id": f"PO-{rec_id}",
                        "vendor_name": v,
                        "amount": f"{amt:.2f}",
                        "payment_date": _weekday_date(rng, year),
                        "category": "Municipal Facilities",
                        "source_url": f"https://data.example.gov/procurement/PO-{rec_id}",
                    }
                )

    # Target vendor: Apex Civic Contractors LLC
    # 2024 baseline: $42,000 across 3 invoices
    for amt, dt in [(14210.50, "2024-03-12"), (13890.25, "2024-07-18"), (13900.00, "2024-10-22")]:
        rec_id += 1
        rows.append(
            {
                "record_id": f"PO-{rec_id}",
                "vendor_name": "Apex Civic Contractors LLC",
                "amount": f"{amt:.2f}",
                "payment_date": dt,
                "category": "Municipal Facilities",
                "source_url": f"https://data.example.gov/procurement/PO-{rec_id}",
            }
        )

    # 2025: 6x+ surge + 6 split purchases clustered just below $25,000 threshold
    split_amts = [24850.00, 24920.00, 24750.00, 24990.00, 24600.00, 24880.00]
    split_dates = ["2025-02-04", "2025-02-11", "2025-03-03", "2025-03-17", "2025-04-08", "2025-04-21"]
    for amt, dt in zip(split_amts, split_dates):
        rec_id += 1
        rows.append(
            {
                "record_id": f"PO-{rec_id}",
                "vendor_name": "Apex Civic Contractors LLC",
                "amount": f"{amt:.2f}",
                "payment_date": dt,
                "category": "Municipal Facilities",
                "source_url": f"https://data.example.gov/procurement/PO-{rec_id}",
            }
        )

    # Additional 2025 invoices for Apex to push >6x surge
    for amt, dt in [(38400.00, "2025-06-09"), (41200.00, "2025-08-14"), (44500.00, "2025-10-02")]:
        rec_id += 1
        rows.append(
            {
                "record_id": f"PO-{rec_id}",
                "vendor_name": "Apex Civic Contractors LLC",
                "amount": f"{amt:.2f}",
                "payment_date": dt,
                "category": "Municipal Facilities",
                "source_url": f"https://data.example.gov/procurement/PO-{rec_id}",
            }
        )

    # 3 exact duplicate invoice pairs (same vendor, amount, date)
    dup_specs = [
        ("Apex Civic Contractors LLC", 19450.00, "2025-05-15"),
        ("Regional Vendor 03 Inc", 8725.40, "2025-06-18"),
        ("Regional Vendor 07 Inc", 11340.80, "2025-09-10"),
    ]
    for v, amt, dt in dup_specs:
        for _ in range(2):
            rec_id += 1
            rows.append(
                {
                    "record_id": f"PO-{rec_id}",
                    "vendor_name": v,
                    "amount": f"{amt:.2f}",
                    "payment_date": dt,
                    "category": "Municipal Facilities",
                    "source_url": f"https://data.example.gov/procurement/PO-{rec_id}",
                }
            )

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["record_id", "vendor_name", "amount", "payment_date", "category", "source_url"])
        w.writeheader()
        w.writerows(rows)

    entity_lookup = {
        "registration_date": "2024-01-10",
        "sources_checked": [
            {"source_name": "SAM.gov Exclusions", "url": "https://sam.gov/search/", "date_accessed": "2026-12-26", "records": 1, "status": "Match Found"},
            {"source_name": "USAspending.gov", "url": "https://www.usaspending.gov", "date_accessed": "2026-12-26", "records": 3, "status": "Checked"},
            {"source_name": "State Corporate Registry", "url": "https://opencorporates.com", "date_accessed": "2026-12-26", "records": 3, "status": "Cluster Found"},
        ],
        "exclusions": [
            {"name": "Apex Civic Contractors LLC", "source": "SAM.gov Exclusions", "exclusion_date": "2025-01-15", "active": True, "url": "https://sam.gov/exclusions/example-001"}
        ],
        "awards": [
            {"award_id": "AWD-2025-881", "amount": 275000.00, "date": "2025-04-21", "url": "https://www.usaspending.gov/award/AWD-2025-881"}
        ],
        "affiliates": [
            {"name": "Apex Civic Contractors LLC", "address": "400 COMMERCE PLAZA STE 200", "officer": "PAT MORGAN"},
            {"name": "Apex Infrastructure Partners LLC", "address": "400 COMMERCE PLAZA STE 200", "officer": "PAT MORGAN"},
            {"name": "Summit Municipal Supply LLC", "address": "400 COMMERCE PLAZA STE 200", "officer": "PAT MORGAN"},
        ],
    }
    with open(ent_path, "w", encoding="utf-8") as f:
        json.dump(entity_lookup, f, indent=2)

    return csv_path, ent_path


def generate_case2_clean(work_dir: Path) -> Path:
    """Clean baseline control table: Benford-conforming, stable peers, no splits/duplicates."""
    rng = random.Random(202602)
    csv_path = work_dir / "case2_clean_baseline.csv"
    vendors = [f"Baseline Supplier {i:02d} Co" for i in range(1, 17)]
    rows = []
    rec_id = 5000
    seen_keys = set()

    for year in (2024, 2025):
        for v in vendors:
            for _ in range(5):
                rec_id += 1
                while True:
                    amt = _benford_amount(rng, 2.3, 4.3)
                    # Keep away from exact $1k multiples and near-threshold clusters
                    if abs(amt % 1000) < 1.0:
                        amt += 37.42
                    if (9000 <= amt < 10000) or (22500 <= amt < 25000):
                        amt = round(amt * 0.77, 2)
                    dt = _weekday_date(rng, year)
                    key = (v, round(amt, 2), dt)
                    if key not in seen_keys:
                        seen_keys.add(key)
                        break
                rows.append(
                    {
                        "record_id": f"INV-{rec_id}",
                        "vendor_name": v,
                        "amount": f"{amt:.2f}",
                        "payment_date": dt,
                        "category": "General Operations",
                        "source_url": f"https://data.example.gov/ops/INV-{rec_id}",
                    }
                )

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["record_id", "vendor_name", "amount", "payment_date", "category", "source_url"])
        w.writeheader()
        w.writerows(rows)
    return csv_path


def generate_case3_tiny(work_dir: Path) -> Path:
    """Tiny N=12 table to verify minimum-sample QA guardrails hold back noisy tests."""
    csv_path = work_dir / "case3_tiny_sample.csv"
    rows = []
    vendors = ["Small Vendor A", "Small Vendor B", "Small Vendor C"]
    for i in range(12):
        rows.append(
            {
                "record_id": f"TINY-{i+1:02d}",
                "vendor_name": vendors[i % 3],
                "amount": f"{1500.0 + i * 213.45:.2f}",
                "payment_date": f"2025-0{(i % 9) + 1}-10",
                "category": "Pilot Program",
                "source_url": "",
            }
        )
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["record_id", "vendor_name", "amount", "payment_date", "category", "source_url"])
        w.writeheader()
        w.writerows(rows)
    return csv_path


def run_cli(input_csv: Path, outdir: Path, subject: str, entity_json: Path | None = None) -> dict:
    cmd = [sys.executable, str(ENGINE_CLI), "--input", str(input_csv), "--outdir", str(outdir), "--subject", subject]
    if entity_json:
        cmd.extend(["--entity-json", str(entity_json)])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    # Find summary JSON
    jsons = list(outdir.glob("*_summary.json"))
    assert len(jsons) == 1, f"Expected 1 summary json in {outdir}, got {jsons}"
    with open(jsons[0], "r", encoding="utf-8") as f:
        return json.load(f)


def verify_libreoffice_zero_errors(xlsx_path: Path) -> tuple[int, int, list[str]]:
    """Recalculate workbook via LibreOffice headless and scan every cell for Excel errors."""
    with tempfile.TemporaryDirectory(prefix="lo_recalc_") as tmp:
        profile_dir = Path(tmp) / "profile"
        recalc_dir = Path(tmp) / "out"
        recalc_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            "soffice",
            f"-env:UserInstallation=file://{profile_dir}",
            "--headless",
            "--convert-to",
            "xlsx",
            "--outdir",
            str(recalc_dir),
            str(xlsx_path),
        ]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        recalc_file = recalc_dir / xlsx_path.name
        assert recalc_file.exists(), f"LibreOffice failed to produce {recalc_file}"

        wb_formulas = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_values = openpyxl.load_workbook(recalc_file, data_only=True)

        formula_count = 0
        errors = []
        for name in wb_formulas.sheetnames:
            ws_f = wb_formulas[name]
            ws_v = wb_values[name]
            for row in ws_f.iter_rows():
                for cell in row:
                    val_f = cell.value
                    if isinstance(val_f, str) and val_f.startswith("="):
                        formula_count += 1
                    val_v = ws_v[cell.coordinate].value
                    if isinstance(val_v, str):
                        for tok in ERROR_TOKENS:
                            if tok in val_v:
                                errors.append(f"{name}!{cell.coordinate} = {val_v} (formula: {val_f})")
        return formula_count, len(errors), errors


def main() -> int:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    data_dir = OUT_ROOT / "inputs"
    data_dir.mkdir(parents=True, exist_ok=True)

    c1_csv, c1_ent = generate_case1_anomalous(data_dir)
    c2_csv = generate_case2_clean(data_dir)
    c3_csv = generate_case3_tiny(data_dir)

    results = []

    # Case 1
    out1 = OUT_ROOT / "case1_anomalous"
    out1.mkdir(parents=True, exist_ok=True)
    res1 = run_cli(c1_csv, out1, "BENCH 01 Anomalous Municipal Procurement", c1_ent)
    f1, e1, errs1 = verify_libreoffice_zero_errors(Path(res1["deliverables"]["excel_workbook"]))
    cats1 = {f["category"] for f in res1["evidence_ledger"]}
    c1_pass = (
        "Threshold-Splitting Cluster" in cats1
        and "Duplicate Payment Candidates" in cats1
        and "Period-over-Period Surge" in cats1
        and "Exclusion List Match" in cats1
        and e1 == 0
        and f1 >= 25
    )
    results.append(("Case 1: Anomalous Procurement", c1_pass, f1, e1, f"Flags={len(res1['evidence_ledger'])}, Cats={sorted(cats1)}", errs1))

    # Case 2
    out2 = OUT_ROOT / "case2_clean"
    out2.mkdir(parents=True, exist_ok=True)
    res2 = run_cli(c2_csv, out2, "BENCH 02 Clean Baseline Control")
    f2, e2, errs2 = verify_libreoffice_zero_errors(Path(res2["deliverables"]["excel_workbook"]))
    c2_pass = (res2["counts"]["tests_high"] == 0 and e2 == 0 and f2 >= 25)
    results.append(("Case 2: Clean Baseline Control", c2_pass, f2, e2, f"HIGH={res2['counts']['tests_high']}, MED={res2['counts']['tests_medium']}, CLEAR={res2['counts']['tests_clear']}", errs2))

    # Case 3
    out3 = OUT_ROOT / "case3_tiny"
    out3.mkdir(parents=True, exist_ok=True)
    res3 = run_cli(c3_csv, out3, "BENCH 03 Tiny Sample N12")
    f3, e3, errs3 = verify_libreoffice_zero_errors(Path(res3["deliverables"]["excel_workbook"]))
    t_map3 = {t["test_id"]: t["status"] for t in res3["tests"]}
    c3_pass = (
        t_map3["T1_PEER_CONCENTRATION"].startswith("HELD BACK")
        and t_map3["T2_BENFORD"].startswith("HELD BACK")
        and t_map3["T3_THRESHOLD_DUPLICATES"].startswith("HELD BACK")
        and t_map3["T4_SYNTHETIC_PATTERN"].startswith("HELD BACK")
        and e3 == 0
        and f3 >= 15
    )
    results.append(("Case 3: Tiny Sample Guardrail (N=12)", c3_pass, f3, e3, f"HeldBack={res3['counts']['tests_held_back']}/5", errs3))

    print("\n=== VALIDATION SCORECARD ===")
    all_ok = True
    for name, passed, f_cnt, err_cnt, detail, err_list in results:
        tag = "PASS" if passed else "FAIL"
        print(f"[{tag}] {name} | Live Formulas: {f_cnt} | Formula Errors: {err_cnt} | {detail}")
        if err_list:
            for e in err_list:
                print(f"   ERR: {e}")
        if not passed:
            all_ok = False

    print(f"\nOVERALL VALIDATION: {'PASS (3/3)' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
