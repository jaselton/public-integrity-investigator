"""Core statistical & public-records integrity tests with minimum-sample guardrails.

All outputs are framed as statistical flags and public-records leads for further
review—never as proof of fraud or wrongdoing.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy.stats import chi2

CONSERVATIVE_DISCLAIMER = (
    "These findings are statistical flags and public-records leads for further review, "
    "not proof of fraud or wrongdoing, and do not constitute legal advice."
)

PROCUREMENT_THRESHOLDS = [10_000, 25_000, 50_000, 100_000, 250_000]

# Minimum-sample guardrails
MIN_N_PEER = 20
MIN_ENTITIES_PEER = 5
MIN_N_BENFORD = 100
MIN_N_THRESHOLD = 20
MIN_N_SYNTHETIC = 30
MIN_N_DATES = 30

COL_CANDIDATES = {
    "entity": [
        "entity", "vendor", "vendor_name", "provider", "provider_name",
        "recipient", "recipient_name", "payee", "organization", "org_name",
        "contractor", "name", "npi_name", "grantee",
    ],
    "amount": [
        "amount", "payment", "payment_amount", "paid", "total_paid",
        "award_amount", "disbursement", "value", "cost", "invoice_amount",
        "spend", "spending", "dollars",
    ],
    "date": [
        "date", "payment_date", "award_date", "service_date", "invoice_date",
        "transaction_date", "action_date", "disbursement_date",
    ],
    "record_id": [
        "record_id", "id", "invoice_id", "award_id", "claim_id",
        "transaction_id", "doc_id", "voucher_id",
    ],
    "peer_group": [
        "peer_group", "category", "naics", "naics_code", "code",
        "procedure_code", "hcpcs", "taxonomy", "department", "agency", "program",
    ],
    "period": ["period", "year", "fiscal_year", "fy"],
    "source_url": ["source_url", "url", "record_url", "link"],
}


def _match_column(columns: List[str], candidates: List[str]) -> Optional[str]:
    lower_map = {c.strip().lower().replace(" ", "_").replace("-", "_"): c for c in columns}
    for cand in candidates:
        if cand in lower_map:
            return lower_map[cand]
    for cand in candidates:
        for norm, orig in lower_map.items():
            if cand in norm:
                return orig
    return None


def load_spending_table(path: str) -> Tuple[pd.DataFrame, Dict[str, Optional[str]]]:
    """Load CSV or XLSX table and normalize core columns."""
    if path.lower().endswith(".xlsx") or path.lower().endswith(".xls"):
        raw = pd.read_excel(path)
    else:
        raw = pd.read_csv(path)

    cols = list(raw.columns)
    mapping = {key: _match_column(cols, cands) for key, cands in COL_CANDIDATES.items()}

    df = pd.DataFrame()
    df["_row_num"] = np.arange(2, len(raw) + 2)  # 1-based Excel row number (header = row 1)

    if mapping["record_id"]:
        df["record_id"] = raw[mapping["record_id"]].astype(str).str.strip()
    else:
        df["record_id"] = [f"ROW-{r}" for r in df["_row_num"]]

    if mapping["entity"]:
        df["entity"] = raw[mapping["entity"]].fillna("UNKNOWN").astype(str).str.strip()
    else:
        df["entity"] = "UNKNOWN"

    if mapping["amount"]:
        cleaned = (
            raw[mapping["amount"]]
            .astype(str)
            .str.replace(r"[$,\s]", "", regex=True)
            .replace({"": np.nan, "nan": np.nan, "None": np.nan})
        )
        df["amount"] = pd.to_numeric(cleaned, errors="coerce")
    else:
        df["amount"] = np.nan

    if mapping["date"]:
        df["date"] = pd.to_datetime(raw[mapping["date"]], errors="coerce")
    else:
        df["date"] = pd.NaT

    if mapping["period"]:
        df["period"] = raw[mapping["period"]].astype(str).str.strip()
    elif df["date"].notna().any():
        df["period"] = df["date"].dt.year.fillna(0).astype(int).astype(str).replace("0", "")
    else:
        df["period"] = ""

    if mapping["peer_group"]:
        df["peer_group"] = raw[mapping["peer_group"]].fillna("ALL").astype(str).str.strip()
    else:
        df["peer_group"] = "ALL"

    if mapping["source_url"]:
        df["source_url"] = raw[mapping["source_url"]].fillna("").astype(str).str.strip()
    else:
        df["source_url"] = ""

    return df, mapping


def _first_digit(val: float) -> Optional[int]:
    if not math.isfinite(val) or val <= 0:
        return None
    s = f"{val:.12e}"
    ch = s[0]
    if "1" <= ch <= "9":
        return int(ch)
    return None


def _robust_z_scores(values: np.ndarray) -> Tuple[np.ndarray, float, float]:
    med = float(np.median(values))
    abs_dev = np.abs(values - med)
    mad = float(np.median(abs_dev))
    if mad > 1e-9:
        z = 0.6745 * (values - med) / mad
        return z, med, mad
    q75, q25 = np.percentile(values, [75, 25])
    iqr = float(q75 - q25)
    if iqr > 1e-9:
        z = (values - med) / (iqr / 1.349)
        return z, med, iqr / 1.349
    std = float(np.std(values))
    if std > 1e-9:
        return (values - med) / std, med, std
    return np.zeros_like(values, dtype=float), med, 0.0


def run_peer_concentration_screen(df: pd.DataFrame) -> Dict[str, Any]:
    valid = df[df["amount"].notna() & (df["amount"] > 0)].copy()
    n_rows = len(valid)
    n_entities = int(valid["entity"].nunique()) if n_rows else 0

    if n_rows < MIN_N_PEER or n_entities < MIN_ENTITIES_PEER:
        return {
            "test_id": "T1_PEER_CONCENTRATION",
            "test_name": "Peer-Group & Concentration Outlier Screen",
            "sample_n": n_rows,
            "distinct_entities": n_entities,
            "status": "HELD BACK - INSUFFICIENT DATA",
            "severity": "HELD_BACK",
            "observed_metric": f"N={n_rows} rows, {n_entities} entities",
            "threshold": f"Requires N>={MIN_N_PEER} and >= {MIN_ENTITIES_PEER} entities",
            "summary": (
                f"Held back: dataset has {n_rows} positive rows across {n_entities} entities "
                f"(minimum {MIN_N_PEER} rows and {MIN_ENTITIES_PEER} entities required)."
            ),
            "peer_median_entity_spend": 0.0,
            "total_spend": float(valid["amount"].sum()) if n_rows else 0.0,
            "top_entity_share": 0.0,
            "top3_share": 0.0,
            "outliers": [],
            "surges": [],
            "flags": [],
        }

    grp = (
        valid.groupby("entity", as_index=False)
        .agg(
            total_amount=("amount", "sum"),
            tx_count=("amount", "count"),
            avg_tx=("amount", "mean"),
            peer_group=("peer_group", lambda s: s.mode().iloc[0] if len(s) else "ALL"),
            sample_record_id=("record_id", "first"),
            sample_row=("_row_num", "first"),
            source_url=("source_url", lambda s: next((x for x in s if x), "")),
        )
        .sort_values("total_amount", ascending=False)
        .reset_index(drop=True)
    )

    grand_total = float(grp["total_amount"].sum())
    z_scores, peer_median, scale = _robust_z_scores(grp["total_amount"].to_numpy(dtype=float))
    grp["robust_z"] = z_scores
    grp["ratio_to_median"] = np.where(peer_median > 0, grp["total_amount"] / peer_median, 0.0)
    grp["share_of_total"] = np.where(grand_total > 0, grp["total_amount"] / grand_total, 0.0)

    top_share = float(grp["share_of_total"].iloc[0])
    top3_share = float(grp["share_of_total"].iloc[:3].sum())

    # Period-over-period surge detection
    surges: List[Dict[str, Any]] = []
    dated_periods = valid[valid["period"].astype(str).str.len() > 0]
    if dated_periods["period"].nunique() >= 2:
        piv = (
            dated_periods.groupby(["entity", "period"], as_index=False)["amount"]
            .sum()
            .sort_values(["entity", "period"])
        )
        for ent, sub in piv.groupby("entity"):
            sub = sub.sort_values("period")
            vals = sub["amount"].to_list()
            pers = sub["period"].to_list()
            for i in range(1, len(vals)):
                prev_v, curr_v = float(vals[i - 1]), float(vals[i])
                if prev_v >= 5_000 and curr_v / prev_v >= 3.0:
                    ratio = curr_v / prev_v
                    surges.append(
                        {
                            "entity": str(ent),
                            "prior_period": str(pers[i - 1]),
                            "surge_period": str(pers[i]),
                            "prior_amount": round(prev_v, 2),
                            "surge_amount": round(curr_v, 2),
                            "surge_multiple": round(ratio, 2),
                            "severity": "HIGH" if ratio >= 5.0 else "MEDIUM",
                        }
                    )
        surges.sort(key=lambda x: x["surge_multiple"], reverse=True)

    # Identify entity outliers (robust_z >= 3.5 and ratio >= 2.5x median)
    outlier_rows: List[Dict[str, Any]] = []
    for idx, row in grp.iterrows():
        is_outlier = (row["robust_z"] >= 3.5 and row["ratio_to_median"] >= 2.5)
        ent_surges = [s for s in surges if s["entity"] == row["entity"]]
        max_surge = max((s["surge_multiple"] for s in ent_surges), default=0.0)
        if is_outlier or max_surge >= 3.0 or idx < min(10, len(grp)):
            flag_reasons = []
            if is_outlier:
                flag_reasons.append(f"Spend {row['ratio_to_median']:.1f}x peer median (robust z={row['robust_z']:.2f})")
            if max_surge >= 3.0:
                flag_reasons.append(f"{max_surge:.1f}x period-over-period surge")
            if row["share_of_total"] >= 0.35:
                flag_reasons.append(f"Concentration {row['share_of_total']*100:.1f}% of total spend")
            outlier_rows.append(
                {
                    "entity": str(row["entity"]),
                    "peer_group": str(row["peer_group"]),
                    "total_amount": round(float(row["total_amount"]), 2),
                    "tx_count": int(row["tx_count"]),
                    "avg_tx": round(float(row["avg_tx"]), 2),
                    "ratio_to_median": round(float(row["ratio_to_median"]), 2),
                    "robust_z": round(float(row["robust_z"]), 2),
                    "share_of_total": round(float(row["share_of_total"]), 4),
                    "max_surge_multiple": round(float(max_surge), 2),
                    "flagged": bool(flag_reasons),
                    "reason": "; ".join(flag_reasons) if flag_reasons else "Peer benchmark context",
                    "sample_record_id": str(row["sample_record_id"]),
                    "sample_row": int(row["sample_row"]),
                    "source_url": str(row["source_url"]),
                }
            )

    flags: List[Dict[str, Any]] = []
    high_outliers = [r for r in outlier_rows if r["robust_z"] >= 5.0 and r["ratio_to_median"] >= 3.0]
    med_outliers = [r for r in outlier_rows if r["robust_z"] >= 3.5 and r["ratio_to_median"] >= 2.5 and r not in high_outliers]
    high_surges = [s for s in surges if s["severity"] == "HIGH"]
    med_surges = [s for s in surges if s["severity"] == "MEDIUM"]

    for r in high_outliers[:5]:
        flags.append(
            {
                "severity": "HIGH",
                "category": "Peer Outlier",
                "claim": (
                    f"Entity '{r['entity']}' received ${r['total_amount']:,.2f} across {r['tx_count']} "
                    f"transactions ({r['ratio_to_median']:.1f}x peer median of ${peer_median:,.2f}; "
                    f"robust z={r['robust_z']:.2f})."
                ),
                "evidence_ref": f"Record {r['sample_record_id']} (Input Row {r['sample_row']})" + (f" | {r['source_url']}" if r["source_url"] else ""),
                "label": "Statistical Flag",
            }
        )
    for r in med_outliers[:5]:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Peer Outlier",
                "claim": (
                    f"Entity '{r['entity']}' received ${r['total_amount']:,.2f} "
                    f"({r['ratio_to_median']:.1f}x peer median; robust z={r['robust_z']:.2f})."
                ),
                "evidence_ref": f"Record {r['sample_record_id']} (Input Row {r['sample_row']})",
                "label": "Statistical Flag",
            }
        )
    for s in high_surges[:5]:
        flags.append(
            {
                "severity": "HIGH",
                "category": "Period-over-Period Surge",
                "claim": (
                    f"Entity '{s['entity']}' payments surged {s['surge_multiple']:.1f}x from "
                    f"${s['prior_amount']:,.2f} ({s['prior_period']}) to ${s['surge_amount']:,.2f} ({s['surge_period']})."
                ),
                "evidence_ref": f"Period comparison {s['prior_period']} -> {s['surge_period']} for '{s['entity']}'",
                "label": "Statistical Flag",
            }
        )
    for s in med_surges[:3]:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Period-over-Period Surge",
                "claim": (
                    f"Entity '{s['entity']}' payments rose {s['surge_multiple']:.1f}x from "
                    f"${s['prior_amount']:,.2f} ({s['prior_period']}) to ${s['surge_amount']:,.2f} ({s['surge_period']})."
                ),
                "evidence_ref": f"Period comparison {s['prior_period']} -> {s['surge_period']} for '{s['entity']}'",
                "label": "Statistical Flag",
            }
        )

    if top_share >= 0.50:
        flags.append(
            {
                "severity": "HIGH",
                "category": "Spend Concentration",
                "claim": (
                    f"Top entity '{grp['entity'].iloc[0]}' accounts for {top_share*100:.1f}% of total "
                    f"screened spend (${grp['total_amount'].iloc[0]:,.2f} of ${grand_total:,.2f})."
                ),
                "evidence_ref": f"Aggregate across {n_rows} rows ({n_entities} entities)",
                "label": "Statistical Flag",
            }
        )
    elif top_share >= 0.35:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Spend Concentration",
                "claim": (
                    f"Top entity '{grp['entity'].iloc[0]}' accounts for {top_share*100:.1f}% of total "
                    f"screened spend across {n_entities} entities."
                ),
                "evidence_ref": f"Aggregate across {n_rows} rows ({n_entities} entities)",
                "label": "Statistical Flag",
            }
        )

    if any(f["severity"] == "HIGH" for f in flags):
        status, sev = "FLAGGED - HIGH", "HIGH"
    elif any(f["severity"] == "MEDIUM" for f in flags):
        status, sev = "FLAGGED - MEDIUM", "MEDIUM"
    else:
        status, sev = "CLEAR", "CLEAR"

    return {
        "test_id": "T1_PEER_CONCENTRATION",
        "test_name": "Peer-Group & Concentration Outlier Screen",
        "sample_n": n_rows,
        "distinct_entities": n_entities,
        "status": status,
        "severity": sev,
        "observed_metric": (
            f"Top share {top_share*100:.1f}%; {len(high_outliers)+len(med_outliers)} outlier(s); "
            f"{len(surges)} surge(s)"
        ),
        "threshold": "Robust z>=3.5 & >=2.5x median; Surge >=3x; Top share >=35%",
        "summary": (
            f"Screened {n_rows:,} transactions across {n_entities:,} entities "
            f"(total ${grand_total:,.2f}, peer median ${peer_median:,.2f}). "
            f"Found {len(high_outliers)} high / {len(med_outliers)} medium peer outliers and {len(surges)} period surge(s)."
        ),
        "peer_median_entity_spend": round(peer_median, 2),
        "total_spend": round(grand_total, 2),
        "top_entity_share": round(top_share, 4),
        "top3_share": round(top3_share, 4),
        "outliers": outlier_rows,
        "surges": surges,
        "flags": flags,
    }


def run_benford_screen(df: pd.DataFrame) -> Dict[str, Any]:
    vals = df["amount"].dropna()
    pos = vals[vals > 0].to_numpy(dtype=float)
    digits = [d for d in (_first_digit(v) for v in pos) if d is not None]
    n = len(digits)

    counts = {d: 0 for d in range(1, 10)}
    for d in digits:
        counts[d] += 1

    table = []
    for d in range(1, 10):
        exp_pct = math.log10(1.0 + 1.0 / d)
        obs_cnt = counts[d]
        obs_pct = obs_cnt / n if n > 0 else 0.0
        exp_cnt = exp_pct * n
        chi_comp = ((obs_cnt - exp_cnt) ** 2 / exp_cnt) if exp_cnt > 0 else 0.0
        table.append(
            {
                "digit": d,
                "observed_count": obs_cnt,
                "observed_pct": round(obs_pct, 6),
                "expected_pct": round(exp_pct, 6),
                "expected_count": round(exp_cnt, 2),
                "abs_diff": round(abs(obs_pct - exp_pct), 6),
                "chi_sq_component": round(chi_comp, 4),
            }
        )

    if n < MIN_N_BENFORD:
        return {
            "test_id": "T2_BENFORD",
            "test_name": "Benford's Law First-Digit Conformity Test",
            "sample_n": n,
            "status": "HELD BACK - INSUFFICIENT DATA",
            "severity": "HELD_BACK",
            "observed_metric": f"N={n} positive amounts",
            "threshold": f"Requires N>={MIN_N_BENFORD} positive amounts",
            "summary": (
                f"Held back: only {n} positive amounts available "
                f"(minimum {MIN_N_BENFORD} required for reliable Benford conformity testing)."
            ),
            "mad": None,
            "chi_square": None,
            "p_value": None,
            "conformity": "HELD_BACK",
            "table": table,
            "flags": [],
        }

    mad = float(np.mean([r["abs_diff"] for r in table]))
    chi_sq = float(sum(r["chi_sq_component"] for r in table))
    p_val = float(chi2.sf(chi_sq, df=8))

    if mad <= 0.006:
        conformity = "Close conformity"
    elif mad <= 0.012:
        conformity = "Acceptable conformity"
    elif mad <= 0.015:
        conformity = "Marginally acceptable conformity"
    else:
        conformity = "Nonconforming"

    flags = []
    if mad > 0.015 and p_val < 0.01:
        status, sev = "FLAGGED - HIGH", "HIGH"
        worst = max(table, key=lambda r: r["abs_diff"])
        flags.append(
            {
                "severity": "HIGH",
                "category": "Benford Nonconformity",
                "claim": (
                    f"First-digit distribution is nonconforming with Benford's Law "
                    f"(MAD={mad:.4f} > 0.015, chi-square={chi_sq:.2f}, p={p_val:.4g}, N={n}). "
                    f"Largest deviation at digit {worst['digit']} "
                    f"(observed {worst['observed_pct']*100:.1f}% vs expected {worst['expected_pct']*100:.1f}%)."
                ),
                "evidence_ref": f"Benford first-digit table across N={n} positive amounts",
                "label": "Statistical Flag",
            }
        )
    elif mad > 0.012 and p_val < 0.05:
        status, sev = "FLAGGED - MEDIUM", "MEDIUM"
        worst = max(table, key=lambda r: r["abs_diff"])
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Benford Deviation",
                "claim": (
                    f"First-digit distribution shows marginal Benford deviation "
                    f"(MAD={mad:.4f}, chi-square={chi_sq:.2f}, p={p_val:.4g}, N={n}; "
                    f"largest shift at digit {worst['digit']})."
                ),
                "evidence_ref": f"Benford first-digit table across N={n} positive amounts",
                "label": "Statistical Flag",
            }
        )
    else:
        status, sev = "CLEAR", "CLEAR"

    return {
        "test_id": "T2_BENFORD",
        "test_name": "Benford's Law First-Digit Conformity Test",
        "sample_n": n,
        "status": status,
        "severity": sev,
        "observed_metric": f"MAD={mad:.4f}, Chi2={chi_sq:.2f} ({conformity})",
        "threshold": "Nonconforming if MAD>0.015 & p<0.01; Marginal if MAD>0.012 & p<0.05",
        "summary": (
            f"Tested N={n:,} positive amounts: MAD={mad:.4f} ({conformity}), "
            f"chi-square={chi_sq:.2f}, p={p_val:.4g}."
        ),
        "mad": round(mad, 6),
        "chi_square": round(chi_sq, 4),
        "p_value": round(p_val, 6),
        "conformity": conformity,
        "table": table,
        "flags": flags,
    }


def run_threshold_duplicate_screen(df: pd.DataFrame) -> Dict[str, Any]:
    valid = df[df["amount"].notna() & (df["amount"] > 0)].copy()
    n = len(valid)

    if n < MIN_N_THRESHOLD:
        return {
            "test_id": "T3_THRESHOLD_DUPLICATES",
            "test_name": "Threshold-Splitting, Duplicates & Round-Number Screen",
            "sample_n": n,
            "status": "HELD BACK - INSUFFICIENT DATA",
            "severity": "HELD_BACK",
            "observed_metric": f"N={n} positive amounts",
            "threshold": f"Requires N>={MIN_N_THRESHOLD} positive amounts",
            "summary": f"Held back: only {n} positive rows (minimum {MIN_N_THRESHOLD} required).",
            "threshold_rows": [],
            "vendor_split_clusters": [],
            "duplicates": [],
            "round_1000_rate": 0.0,
            "round_1000_count": 0,
            "flags": [],
        }

    # 1. Procurement threshold clustering: [0.90*T, T) vs [T, 1.10*T]
    threshold_rows = []
    vendor_clusters = []
    flags = []

    for T in PROCUREMENT_THRESHOLDS:
        low_band = valid[(valid["amount"] >= 0.90 * T) & (valid["amount"] < T)]
        high_band = valid[(valid["amount"] >= T) & (valid["amount"] <= 1.10 * T)]
        below_cnt = int(len(low_band))
        above_cnt = int(len(high_band))
        ratio = (below_cnt / above_cnt) if above_cnt > 0 else float(below_cnt)
        below_vol = float(low_band["amount"].sum())

        threshold_rows.append(
            {
                "threshold": T,
                "near_below_band": f"${int(0.90*T):,}–${T-1:,}",
                "near_below_count": below_cnt,
                "just_above_count": above_cnt,
                "below_to_above_ratio": round(ratio, 2),
                "near_below_volume": round(below_vol, 2),
            }
        )

        # Vendor-level clustering just below T ([0.88*T, T))
        v_band = valid[(valid["amount"] >= 0.88 * T) & (valid["amount"] < T)]
        if len(v_band) >= 3:
            for ent, sub in v_band.groupby("entity"):
                if len(sub) >= 3:
                    rec_ids = sub["record_id"].astype(str).tolist()[:5]
                    rows_list = sub["_row_num"].astype(int).tolist()[:5]
                    sev = "HIGH" if len(sub) >= 4 else "MEDIUM"
                    cluster = {
                        "entity": str(ent),
                        "threshold": T,
                        "count": int(len(sub)),
                        "total_amount": round(float(sub["amount"].sum()), 2),
                        "sample_records": ", ".join(rec_ids),
                        "sample_rows": rows_list,
                        "severity": sev,
                    }
                    vendor_clusters.append(cluster)
                    flags.append(
                        {
                            "severity": sev,
                            "category": "Threshold-Splitting Cluster",
                            "claim": (
                                f"Entity '{ent}' has {len(sub)} transactions clustered just below the "
                                f"${T:,} threshold (range ${int(0.88*T):,}–${T-1:,}), totaling "
                                f"${sub['amount'].sum():,.2f}."
                            ),
                            "evidence_ref": f"Records {', '.join(rec_ids)} (Rows {', '.join(map(str, rows_list))})",
                            "label": "Statistical Flag",
                        }
                    )

        if below_cnt >= 5 and ratio >= 3.0 and not any(c["threshold"] == T for c in vendor_clusters):
            flags.append(
                {
                    "severity": "MEDIUM",
                    "category": "Threshold Clustering",
                    "claim": (
                        f"Dataset shows {below_cnt} transactions just below ${T:,} vs {above_cnt} "
                        f"just above (ratio {ratio:.1f}x; volume ${below_vol:,.2f})."
                    ),
                    "evidence_ref": f"Threshold band ${int(0.90*T):,}–${T-1:,}",
                    "label": "Statistical Flag",
                }
            )

    # 2. Exact duplicate candidates (entity + rounded amount + date if dates exist)
    valid["amt_round"] = valid["amount"].round(2)
    has_dates = valid["date"].notna().sum() >= max(5, int(0.5 * n))
    if has_dates:
        valid["date_str"] = valid["date"].dt.strftime("%Y-%m-%d").fillna("NO_DATE")
        dup_cols = ["entity", "amt_round", "date_str"]
    else:
        valid["date_str"] = "N/A"
        dup_cols = ["entity", "amt_round"]

    dup_groups = valid.groupby(dup_cols, as_index=False).agg(
        occurrences=("amount", "count"),
        total_amount=("amount", "sum"),
        record_ids=("record_id", lambda s: ", ".join(s.astype(str).tolist()[:5])),
        row_nums=("_row_num", lambda s: ", ".join(map(str, s.astype(int).tolist()[:5]))),
    )
    dup_hits = dup_groups[dup_groups["occurrences"] >= 2].sort_values("total_amount", ascending=False)

    duplicates = []
    for _, r in dup_hits.head(25).iterrows():
        excess_exposure = float(r["amt_round"]) * (int(r["occurrences"]) - 1)
        duplicates.append(
            {
                "entity": str(r["entity"]),
                "date": str(r["date_str"]),
                "amount": round(float(r["amt_round"]), 2),
                "occurrences": int(r["occurrences"]),
                "duplicate_exposure": round(excess_exposure, 2),
                "record_ids": str(r["record_ids"]),
                "row_nums": str(r["row_nums"]),
            }
        )

    if len(duplicates) >= 3 and has_dates:
        total_exp = sum(d["duplicate_exposure"] for d in duplicates)
        flags.append(
            {
                "severity": "HIGH",
                "category": "Duplicate Payment Candidates",
                "claim": (
                    f"Detected {len(duplicates)} exact duplicate (entity, amount, date) groups "
                    f"with potential duplicate exposure of ${total_exp:,.2f}."
                ),
                "evidence_ref": f"Top match: {duplicates[0]['entity']} ({duplicates[0]['record_ids']})",
                "label": "Statistical Flag",
            }
        )
    elif len(duplicates) >= 1 and has_dates:
        total_exp = sum(d["duplicate_exposure"] for d in duplicates)
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Duplicate Payment Candidates",
                "claim": (
                    f"Detected {len(duplicates)} exact duplicate (entity, amount, date) group(s) "
                    f"with potential duplicate exposure of ${total_exp:,.2f}."
                ),
                "evidence_ref": f"Top match: {duplicates[0]['entity']} ({duplicates[0]['record_ids']})",
                "label": "Statistical Flag",
            }
        )

    # 3. Round-number screen (exact multiples of $1,000 among amounts >= $1,000)
    ge_1000 = valid[valid["amount"] >= 1000]
    n_ge_1000 = len(ge_1000)
    round_1000_cnt = int(((ge_1000["amount"] % 1000).abs() < 1e-6).sum()) if n_ge_1000 else 0
    round_1000_rate = (round_1000_cnt / n_ge_1000) if n_ge_1000 > 0 else 0.0

    if n_ge_1000 >= 30 and round_1000_rate >= 0.65:
        flags.append(
            {
                "severity": "HIGH",
                "category": "Excessive Round-Number Amounts",
                "claim": (
                    f"{round_1000_cnt} of {n_ge_1000} amounts >= $1,000 ({round_1000_rate*100:.1f}%) "
                    f"are exact multiples of $1,000."
                ),
                "evidence_ref": f"Round-number scan across N={n_ge_1000} transactions >= $1,000",
                "label": "Statistical Flag",
            }
        )
    elif n_ge_1000 >= 30 and round_1000_rate >= 0.40:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Elevated Round-Number Amounts",
                "claim": (
                    f"{round_1000_cnt} of {n_ge_1000} amounts >= $1,000 ({round_1000_rate*100:.1f}%) "
                    f"are exact multiples of $1,000."
                ),
                "evidence_ref": f"Round-number scan across N={n_ge_1000} transactions >= $1,000",
                "label": "Statistical Flag",
            }
        )

    if any(f["severity"] == "HIGH" for f in flags):
        status, sev = "FLAGGED - HIGH", "HIGH"
    elif any(f["severity"] == "MEDIUM" for f in flags):
        status, sev = "FLAGGED - MEDIUM", "MEDIUM"
    else:
        status, sev = "CLEAR", "CLEAR"

    return {
        "test_id": "T3_THRESHOLD_DUPLICATES",
        "test_name": "Threshold-Splitting, Duplicates & Round-Number Screen",
        "sample_n": n,
        "status": status,
        "severity": sev,
        "observed_metric": (
            f"{len(vendor_clusters)} split cluster(s); {len(duplicates)} duplicate group(s); "
            f"round-$1k rate {round_1000_rate*100:.1f}%"
        ),
        "threshold": ">=3 vendor tx below threshold; >=1 exact dup w/ date; round-$1k >=40%",
        "summary": (
            f"Screened {n:,} transactions: {len(vendor_clusters)} vendor threshold-splitting cluster(s), "
            f"{len(duplicates)} exact duplicate group(s), and {round_1000_rate*100:.1f}% exact $1,000 multiples."
        ),
        "threshold_rows": threshold_rows,
        "vendor_split_clusters": vendor_clusters,
        "duplicates": duplicates,
        "round_1000_rate": round(round_1000_rate, 4),
        "round_1000_count": round_1000_cnt,
        "flags": flags,
    }


def run_synthetic_pattern_screen(df: pd.DataFrame) -> Dict[str, Any]:
    valid = df[df["amount"].notna() & (df["amount"] > 0)].copy()
    n = len(valid)

    if n < MIN_N_SYNTHETIC:
        return {
            "test_id": "T4_SYNTHETIC_PATTERN",
            "test_name": "Fabricated-Data & Synthetic-Pattern Screen",
            "sample_n": n,
            "status": "HELD BACK - INSUFFICIENT DATA",
            "severity": "HELD_BACK",
            "observed_metric": f"N={n} positive amounts",
            "threshold": f"Requires N>={MIN_N_SYNTHETIC} positive amounts",
            "summary": f"Held back: only {n} positive rows (minimum {MIN_N_SYNTHETIC} required).",
            "metrics": {},
            "flags": [],
        }

    amounts = valid["amount"].to_numpy(dtype=float)
    mean_v = float(np.mean(amounts))
    std_v = float(np.std(amounts))
    cv = (std_v / mean_v) if mean_v > 0 else 0.0

    # Integer last-digit uniformity (excluding exact multiples of 100)
    non_round100 = amounts[np.abs(amounts % 100) > 1e-6]
    last_digit_p = None
    last_digit_chi2 = None
    if len(non_round100) >= 30:
        last_digits = (np.floor(non_round100).astype(np.int64) % 10)
        obs = np.array([(last_digits == d).sum() for d in range(10)], dtype=float)
        exp = np.full(10, len(non_round100) / 10.0)
        last_digit_chi2 = float(np.sum((obs - exp) ** 2 / exp))
        last_digit_p = float(chi2.sf(last_digit_chi2, df=9))

    # Non-zero trailing cents dominance
    cents = np.round((amounts - np.floor(amounts)) * 100).astype(int)
    nonzero_cents = cents[cents > 0]
    top_cent_share = 0.0
    top_cent_val = None
    if len(nonzero_cents) >= 20:
        c_counter = Counter(nonzero_cents.tolist())
        top_cent_val, top_cent_cnt = c_counter.most_common(1)[0]
        top_cent_share = top_cent_cnt / len(nonzero_cents)

    # Weekend transaction rate (when dates available)
    dated = valid[valid["date"].notna()]
    weekend_rate = None
    weekend_cnt = 0
    if len(dated) >= MIN_N_DATES:
        wknd = dated["date"].dt.dayofweek >= 5
        weekend_cnt = int(wknd.sum())
        weekend_rate = weekend_cnt / len(dated)

    flags = []
    if cv < 0.05 and valid["entity"].nunique() >= 3:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Suspiciously Uniform Variance",
                "claim": (
                    f"Transaction amounts exhibit unusually low dispersion (CV={cv:.4f} < 0.05 "
                    f"across N={n} rows and {valid['entity'].nunique()} entities)."
                ),
                "evidence_ref": f"Amount distribution across N={n} rows",
                "label": "Statistical Flag",
            }
        )
    if top_cent_share >= 0.35 and len(nonzero_cents) >= 20:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Repeated Trailing Decimal",
                "claim": (
                    f"Trailing decimal '.{top_cent_val:02d}' accounts for {top_cent_share*100:.1f}% "
                    f"of all {len(nonzero_cents)} non-integer amounts."
                ),
                "evidence_ref": f"Decimal analysis across N={len(nonzero_cents)} non-integer amounts",
                "label": "Statistical Flag",
            }
        )
    if weekend_rate is not None and weekend_rate >= 0.35:
        flags.append(
            {
                "severity": "HIGH",
                "category": "Weekend Billing Spike",
                "claim": (
                    f"{weekend_cnt} of {len(dated)} dated transactions ({weekend_rate*100:.1f}%) "
                    f"fall on Saturday or Sunday."
                ),
                "evidence_ref": f"Date distribution across N={len(dated)} dated rows",
                "label": "Statistical Flag",
            }
        )
    elif weekend_rate is not None and weekend_rate >= 0.25:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Elevated Weekend Activity",
                "claim": (
                    f"{weekend_cnt} of {len(dated)} dated transactions ({weekend_rate*100:.1f}%) "
                    f"fall on Saturday or Sunday."
                ),
                "evidence_ref": f"Date distribution across N={len(dated)} dated rows",
                "label": "Statistical Flag",
            }
        )
    if last_digit_p is not None and last_digit_p < 0.001 and len(non_round100) >= 50:
        flags.append(
            {
                "severity": "MEDIUM",
                "category": "Last-Digit Non-Uniformity",
                "claim": (
                    f"Integer last digits deviate strongly from uniformity "
                    f"(chi-square={last_digit_chi2:.2f}, p={last_digit_p:.4g}, N={len(non_round100)})."
                ),
                "evidence_ref": f"Last-digit test across N={len(non_round100)} non-round amounts",
                "label": "Statistical Flag",
            }
        )

    if any(f["severity"] == "HIGH" for f in flags):
        status, sev = "FLAGGED - HIGH", "HIGH"
    elif any(f["severity"] == "MEDIUM" for f in flags):
        status, sev = "FLAGGED - MEDIUM", "MEDIUM"
    else:
        status, sev = "CLEAR", "CLEAR"

    wknd_str = f"{weekend_rate*100:.1f}%" if weekend_rate is not None else "N/A"
    return {
        "test_id": "T4_SYNTHETIC_PATTERN",
        "test_name": "Fabricated-Data & Synthetic-Pattern Screen",
        "sample_n": n,
        "status": status,
        "severity": sev,
        "observed_metric": f"CV={cv:.3f}; Weekend={wknd_str}; Top cent={top_cent_share*100:.1f}%",
        "threshold": "CV<0.05; Weekend>=25%; Repeated non-zero cent>=35%; Last-digit p<0.001",
        "summary": (
            f"Screened N={n:,} amounts: CV={cv:.3f}, weekend share={wknd_str}, "
            f"top non-zero trailing cent share={top_cent_share*100:.1f}%."
        ),
        "metrics": {
            "cv": round(cv, 4),
            "last_digit_chi2": round(last_digit_chi2, 4) if last_digit_chi2 is not None else None,
            "last_digit_p": round(last_digit_p, 6) if last_digit_p is not None else None,
            "top_cent_val": top_cent_val,
            "top_cent_share": round(top_cent_share, 4),
            "weekend_count": weekend_cnt,
            "dated_count": len(dated),
            "weekend_rate": round(weekend_rate, 4) if weekend_rate is not None else None,
        },
        "flags": flags,
    }


def run_entity_affiliation_screen(entity_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not entity_data:
        return {
            "test_id": "T5_ENTITY_AFFILIATION",
            "test_name": "Entity, Exclusion & Affiliation Risk Cross-Check",
            "sample_n": 0,
            "status": "HELD BACK - INSUFFICIENT DATA",
            "severity": "HELD_BACK",
            "observed_metric": "No entity-lookup JSON provided",
            "threshold": "Requires public-records entity JSON (SAM/LEIE/NPPES/SOS/990)",
            "summary": "Held back: no structured public-records entity JSON supplied for this run.",
            "sources_checked": [],
            "flags": [],
        }

    exclusions = entity_data.get("exclusions", [])
    awards = entity_data.get("awards", [])
    affiliates = entity_data.get("affiliates", [])
    sources = entity_data.get("sources_checked", [])
    reg_date_str = entity_data.get("registration_date")

    flags = []
    # 1. Exclusion overlap & post-exclusion awards
    for ex in exclusions:
        ex_name = ex.get("name", "Unknown")
        ex_src = ex.get("source", "SAM.gov / HHS-OIG LEIE")
        ex_date = ex.get("exclusion_date", "")
        ex_url = ex.get("url", "")
        if ex.get("active", True):
            flags.append(
                {
                    "severity": "HIGH",
                    "category": "Exclusion List Match",
                    "claim": f"Active exclusion record found for '{ex_name}' in {ex_src} (effective {ex_date or 'unspecified'}).",
                    "evidence_ref": f"{ex_src} | {ex_url or ex.get('record_id', 'Public exclusion index')}",
                    "label": "Public-Records Lead",
                }
            )
        if ex_date:
            try:
                ex_dt = datetime.fromisoformat(ex_date[:10])
                for aw in awards:
                    aw_date = aw.get("date", "")
                    if aw_date:
                        aw_dt = datetime.fromisoformat(aw_date[:10])
                        if aw_dt > ex_dt:
                            flags.append(
                                {
                                    "severity": "HIGH",
                                    "category": "Post-Exclusion Award",
                                    "claim": (
                                        f"Public award of ${float(aw.get('amount', 0)):,.2f} dated {aw_date} "
                                        f"post-dates exclusion effective {ex_date} for '{ex_name}'."
                                    ),
                                    "evidence_ref": f"Award {aw.get('award_id', 'N/A')} | {aw.get('url', '')}",
                                    "label": "Public-Records Lead",
                                }
                            )
            except ValueError:
                pass

    # 2. Shared address / officer clusters
    addr_map: Dict[str, List[str]] = defaultdict(list)
    off_map: Dict[str, List[str]] = defaultdict(list)
    for aff in affiliates:
        nm = aff.get("name", "Unknown")
        if aff.get("address"):
            addr_map[aff["address"].strip().upper()].append(nm)
        if aff.get("officer"):
            off_map[aff["officer"].strip().upper()].append(nm)

    for addr, ents in addr_map.items():
        if len(ents) >= 3:
            flags.append(
                {
                    "severity": "HIGH",
                    "category": "Shared-Address Entity Cluster",
                    "claim": f"{len(ents)} related entities share address '{addr}': {', '.join(ents[:5])}.",
                    "evidence_ref": "Corporate registry / NPPES address cross-check",
                    "label": "Public-Records Lead",
                }
            )
    for off, ents in off_map.items():
        if len(ents) >= 3:
            flags.append(
                {
                    "severity": "HIGH",
                    "category": "Shared-Officer Network",
                    "claim": f"Authorized official/officer '{off}' is linked to {len(ents)} entities: {', '.join(ents[:5])}.",
                    "evidence_ref": "Corporate registry / NPPES officer cross-check",
                    "label": "Public-Records Lead",
                }
            )

    # 3. Award-to-entity-age anomaly
    if reg_date_str and awards:
        try:
            reg_dt = datetime.fromisoformat(reg_date_str[:10])
            for aw in awards:
                aw_amt = float(aw.get("amount", 0))
                aw_date = aw.get("date", "")
                if aw_amt >= 250_000 and aw_date:
                    aw_dt = datetime.fromisoformat(aw_date[:10])
                    age_days = (aw_dt - reg_dt).days
                    if 0 <= age_days <= 180:
                        flags.append(
                            {
                                "severity": "MEDIUM",
                                "category": "New-Entity Large Award",
                                "claim": (
                                    f"Entity received ${aw_amt:,.2f} award ({aw_date}) only {age_days} days "
                                    f"after registration ({reg_date_str})."
                                ),
                                "evidence_ref": f"Award {aw.get('award_id', 'N/A')} vs SOS registration {reg_date_str}",
                                "label": "Public-Records Lead",
                            }
                        )
        except ValueError:
            pass

    n_checked = len(sources) + len(exclusions) + len(affiliates) + len(awards)
    if any(f["severity"] == "HIGH" for f in flags):
        status, sev = "FLAGGED - HIGH", "HIGH"
    elif any(f["severity"] == "MEDIUM" for f in flags):
        status, sev = "FLAGGED - MEDIUM", "MEDIUM"
    else:
        status, sev = "CLEAR", "CLEAR"

    return {
        "test_id": "T5_ENTITY_AFFILIATION",
        "test_name": "Entity, Exclusion & Affiliation Risk Cross-Check",
        "sample_n": max(1, n_checked),
        "status": status,
        "severity": sev,
        "observed_metric": f"{len(exclusions)} exclusion(s); {len(affiliates)} affiliate(s); {len(sources)} source(s)",
        "threshold": "Active exclusion, post-exclusion award, >=3 shared addr/officer, or <180d >=$250k award",
        "summary": (
            f"Cross-checked {len(sources)} public source(s), {len(exclusions)} exclusion record(s), "
            f"and {len(affiliates)} affiliated entity record(s). Raised {len(flags)} public-records lead(s)."
        ),
        "sources_checked": sources,
        "flags": flags,
    }


def compile_investigation(
    subject: str,
    df: Optional[pd.DataFrame],
    col_mapping: Optional[Dict[str, Optional[str]]],
    entity_data: Optional[Dict[str, Any]],
    input_path: Optional[str] = None,
) -> Dict[str, Any]:
    if df is not None:
        t1 = run_peer_concentration_screen(df)
        t2 = run_benford_screen(df)
        t3 = run_threshold_duplicate_screen(df)
        t4 = run_synthetic_pattern_screen(df)
        total_rows = int(len(df))
        pos_rows = int((df["amount"].notna() & (df["amount"] > 0)).sum())
        total_spend = float(df.loc[df["amount"].notna() & (df["amount"] > 0), "amount"].sum())
        distinct_entities = int(df["entity"].nunique())
        date_min = df["date"].min().strftime("%Y-%m-%d") if df["date"].notna().any() else "N/A"
        date_max = df["date"].max().strftime("%Y-%m-%d") if df["date"].notna().any() else "N/A"
    else:
        empty_df = pd.DataFrame(columns=["record_id", "entity", "amount", "date", "period", "peer_group", "source_url", "_row_num"])
        t1 = run_peer_concentration_screen(empty_df)
        t2 = run_benford_screen(empty_df)
        t3 = run_threshold_duplicate_screen(empty_df)
        t4 = run_synthetic_pattern_screen(empty_df)
        total_rows, pos_rows, total_spend, distinct_entities = 0, 0, 0.0, 0
        date_min, date_max = "N/A", "N/A"

    t5 = run_entity_affiliation_screen(entity_data)
    tests = [t1, t2, t3, t4, t5]

    all_flags: List[Dict[str, Any]] = []
    for t in tests:
        for f in t.get("flags", []):
            item = dict(f)
            item["test_id"] = t["test_id"]
            item["test_name"] = t["test_name"]
            all_flags.append(item)

    # Assign sequential flag IDs
    sev_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    all_flags.sort(key=lambda x: sev_order.get(x["severity"], 9))
    for i, f in enumerate(all_flags, start=1):
        f["flag_id"] = f"FLAG-{i:03d}"

    high_cnt = sum(1 for t in tests if t["severity"] == "HIGH")
    med_cnt = sum(1 for t in tests if t["severity"] == "MEDIUM")
    clear_cnt = sum(1 for t in tests if t["severity"] == "CLEAR")
    held_cnt = sum(1 for t in tests if t["severity"] == "HELD_BACK")

    if high_cnt > 0:
        overall_tier = "ELEVATED REVIEW — HIGH STATISTICAL FLAGS"
    elif med_cnt > 0:
        overall_tier = "TARGETED REVIEW — MODERATE STATISTICAL FLAGS"
    elif clear_cnt > 0:
        overall_tier = "BASELINE CLEAR — NO ELEVATED FLAGS"
    else:
        overall_tier = "INSUFFICIENT DATA — TESTS HELD BACK"

    sources_index = []
    if input_path:
        sources_index.append(
            {
                "source_name": "Primary Public Spending / Billing Table",
                "reference": input_path,
                "date_accessed": datetime.now().strftime("%Y-%m-%d"),
                "records": total_rows,
                "status": "Screened",
            }
        )
    for src in t5.get("sources_checked", []):
        sources_index.append(
            {
                "source_name": src.get("source_name", "Public Registry"),
                "reference": src.get("url", src.get("reference", "Public API")),
                "date_accessed": src.get("date_accessed", datetime.now().strftime("%Y-%m-%d")),
                "records": src.get("records", 1),
                "status": src.get("status", "Checked"),
            }
        )
    if not sources_index:
        sources_index.append(
            {
                "source_name": "No external sources recorded",
                "reference": "N/A",
                "date_accessed": datetime.now().strftime("%Y-%m-%d"),
                "records": 0,
                "status": "Pending",
            }
        )

    return {
        "subject": subject,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "disclaimer": CONSERVATIVE_DISCLAIMER,
        "overall_tier": overall_tier,
        "counts": {
            "total_rows": total_rows,
            "positive_rows": pos_rows,
            "distinct_entities": distinct_entities,
            "total_spend": round(total_spend, 2),
            "date_min": date_min,
            "date_max": date_max,
            "tests_high": high_cnt,
            "tests_medium": med_cnt,
            "tests_clear": clear_cnt,
            "tests_held_back": held_cnt,
            "total_flags": len(all_flags),
        },
        "column_mapping": col_mapping or {},
        "tests": tests,
        "evidence_ledger": all_flags,
        "sources_index": sources_index,
    }


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return s or "public_integrity_case"
