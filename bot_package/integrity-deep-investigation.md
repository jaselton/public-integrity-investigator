---
name: "integrity-deep-investigation"
description: "Full public-records forensic screening workflow that sets up and runs the public screening engine to produce an 8-tab live-formula Excel evidence workbook, source-cited Findings Memo (.docx and .md), JSON summary, and targeted FOIA draft with strict QA guardrails."
---
# Full Public-Records Integrity Investigation Workflow

Use this workflow when a user uploads a public spending, procurement, grant, Medicaid/Medicare billing, or nonprofit disbursement table (`.csv` or `.xlsx`), or wants a complete evidence package combining public-records lookups with statistical screening.

## 1. Intake & Input Preparation
- Accept any `.csv` or `.xlsx` spending/billing table. The engine auto-detects common column names (`vendor_name`/`provider`/`recipient`, `amount`/`paid`/`award_amount`, `date`/`payment_date`, `record_id`/`invoice_id`, `category`/`naics`/`procedure_code`, `source_url`).
- If the user also ran public-records lookups (SAM.gov, USAspending, HHS-OIG LEIE, NPPES, IRS 990s, state corporate registries), save the structured lookup findings to a JSON file (`entity_lookup.json`) with keys: `registration_date`, `sources_checked`, `exclusions`, `awards`, `affiliates`.

## 2. Set Up and Run the Screening Engine
The engine is maintained at https://github.com/jaselton/public-integrity-investigator. Reuse an existing copy of this public repository if available; otherwise, clone it into a persistent, writable working directory. Do not overwrite or delete an existing directory that is incomplete or unrelated. If you already know where a compatible local copy is stored, set `PUBLIC_INTEGRITY_DIR` to that directory before running the setup.

Run the following setup and the screening command in the same Bash shell, from the same working directory:

```bash
setup_integrity_engine() {
  export PYTHONDONTWRITEBYTECODE=1
  ENGINE_DIR=""
  for candidate in "$PUBLIC_INTEGRITY_DIR" "$PWD" "$PWD/public-integrity-investigator" "$HOME/public-integrity-investigator"; do
    if [ -n "$candidate" ] && [ -f "$candidate/engine/screen_public_data.py" ] && [ -f "$candidate/requirements.txt" ] && [ -f "$candidate/examples/sample_a_municipal_procurement.csv" ]; then
      ENGINE_DIR="$(cd "$candidate" && pwd)"
      break
    fi
  done

  if [ -z "$ENGINE_DIR" ]; then
    ENGINE_DIR="$PWD/public-integrity-investigator"
    if [ -e "$ENGINE_DIR" ]; then
      ENGINE_DIR="$PWD/public-integrity-investigator-engine"
    fi
    if [ -e "$ENGINE_DIR" ]; then
      if [ ! -f "$ENGINE_DIR/engine/screen_public_data.py" ] || [ ! -f "$ENGINE_DIR/requirements.txt" ] || [ ! -f "$ENGINE_DIR/examples/sample_a_municipal_procurement.csv" ]; then
        echo "Cannot set up the engine: $ENGINE_DIR already exists and is not a compatible copy. Use another working directory." >&2
        return 1
      fi
    else
      git clone https://github.com/jaselton/public-integrity-investigator "$ENGINE_DIR" || return 1
    fi
  fi

  ENGINE_PYTHON=python3
  if [ -x "$ENGINE_DIR/.venv/bin/python" ]; then
    ENGINE_PYTHON="$ENGINE_DIR/.venv/bin/python"
  fi
  if ! "$ENGINE_PYTHON" -c "import numpy, pandas, scipy, openpyxl, docx" >/dev/null 2>&1; then
    python3 -m venv "$ENGINE_DIR/.venv" || return 1
    ENGINE_PYTHON="$ENGINE_DIR/.venv/bin/python"
    "$ENGINE_PYTHON" -m pip install -r "$ENGINE_DIR/requirements.txt" || return 1
  fi
}

setup_integrity_engine
```

If setup fails, stop and resolve the error before running the engine. Git, Python 3.10 or later, and internet access for the initial download are required. If cloning is unavailable but the repository can be downloaded, download the repository ZIP from GitHub, extract it into the working directory, and set `PUBLIC_INTEGRITY_DIR` to the extracted folder.

Keep the user's input files and investigation outputs outside the engine repository. Use absolute paths for the user's input and output files so they do not depend on the current directory:

```bash
"$ENGINE_PYTHON" "$ENGINE_DIR/engine/screen_public_data.py" \
  --input "<path_to_csv_or_xlsx>" \
  --outdir "<output_directory>" \
  --subject "<Investigation Subject Name>"
```

Add `--entity-json "<path_to_entity_lookup.json>"` only when entity-lookup findings are available.

The engine automatically runs 5 minimum-sample-guarded screening modules:
1. **Peer-Group & Concentration Outlier Screen** (MAD/IQR robust z-score vs. peer median, top-entity spend share, YoY period-over-period surge >= 3x). Guardrail: requires `N >= 20` rows and `>= 5` distinct entities.
2. **Benford's Law First-Digit Conformity Test** (Nigrini MAD and Chi-Square df=8). Guardrail: strictly **HELD BACK** if `N < 100` positive amounts.
3. **Threshold-Splitting, Duplicates & Round-Number Screen** (clustering in 90–100% below $10k, $25k, $50k, $100k, $250k; exact `(entity, amount, date)` duplicate candidates; exact $1,000 multiple rate). Guardrail: requires `N >= 20`.
4. **Fabricated-Data & Synthetic-Pattern Screen** (coefficient of variation, integer last-digit chi-square, repeated non-zero trailing cents, weekend billing rate). Guardrail: requires `N >= 30` (and `N >= 30` dated rows for weekend checks).
5. **Entity, Exclusion & Affiliation Risk Cross-Check** (active exclusions, post-exclusion awards, shared-address/officer clusters >= 3 entities, <180-day entity receiving >= $250k award).

## 3. Deliverables Produced
Verify all 4 files exist in `--outdir`:
1. **`<slug>_evidence_workbook.xlsx`** — 8-tab institutional live-formula workbook:
   - `Executive Summary` (cross-linked live KPIs, overall tier, confidence warning banner, disclaimer)
   - `Signal Scorecard` (every test, sample N, status, live `COUNTIF` totals)
   - `Outlier Records` (live `RANK`, `Ratio to Peer Median`, `Share of Total Spend`, `SUM`/`MEDIAN`)
   - `Benford & Integrity` (live `LOG10(1+1/d)`, observed %, MAD, Chi-Square components, synthetic metrics)
   - `Threshold & Duplicates` (live below/above ratios and duplicate exposure `SUM`)
   - `Entity & Source Index` (every public source checked, URL/reference, date accessed)
   - `Evidence Ledger` (claim-by-claim log tying every `FLAG-###` to exact record ID / row / URL)
   - `Methodology & Guardrails` (plain-English definitions, minimum-N rules, legal notice)
2. **`<slug>_lead_memo.md`** and **`<slug>_lead_memo.docx`** — Screenshot-friendly Executive Summary, Signal Scorecard, Verified Public Sources, Data Gaps, and a customized **FOIA / State Public Records Request Draft**. Review that draft with `integrity-foia-memo`, then refine it with `integrity-federal-foia` for federal agencies or `integrity-state-pir` for state and local bodies (or `integrity-records-request` for informal clerk, court, or archive copies).
3. **`<slug>_summary.json`** — Machine-readable investigation summary.

## 4. Mandatory Pre-Delivery QA Checklist
Before presenting deliverables to the user:
- [ ] Every flag in the summary is tied to a specific `FLAG-###`, record ID / row number, or verified public URL.
- [ ] Any test with insufficient sample size is clearly reported as `HELD BACK - INSUFFICIENT DATA` (never over-interpreted).
- [ ] Zero accusatory language ("fraudster", "guilty", "stole")—use strictly conservative labels (`Statistical Flag`, `Public-Records Lead`).
- [ ] Mandatory notice included: *"These findings are statistical flags and public-records leads for further review, not proof of fraud or wrongdoing, and do not constitute legal advice."*
