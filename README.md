# Public-Records Fraud & Program Integrity Investigator

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="launch-still.webp">
  <img src="launch.webp" width="100%" alt="Public Integrity Investigator. Follow the formulas.">
</picture>


A public-records screening toolkit that turns spending or billing data into an eight-tab Excel evidence workbook with live formulas, a source-cited findings memo in Markdown and Word, a JSON summary, and a draft records request for review.

The companion **Public-Records Fraud Investigator** Grok Bot template uses this repository. It fetches the engine automatically when needed and uses the skills in `bot_package/`.

## Installation

Requires Python 3.10 or later and Git. LibreOffice is only needed to run the validation suite, which recalculates workbook formulas.

```bash
git clone https://github.com/jaselton/public-integrity-investigator
cd public-integrity-investigator
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`. The remaining commands assume the virtual environment is active; `python3` can be used instead of `python` if the dependencies are installed in that interpreter.

## Usage

Run these commands from the repository root. To screen the synthetic municipal example:

```bash
python engine/screen_public_data.py \
  --input examples/sample_a_municipal_procurement.csv \
  --entity-json examples/sample_a_entity_lookup.json \
  --outdir outputs/sample_a \
  --subject "SYNTHETIC Sample A - Municipal Procurement"
```

To screen your own CSV or Excel file:

```bash
python engine/screen_public_data.py \
  --input spending.csv \
  --outdir outputs/my_investigation \
  --subject "Municipal Procurement FY2024-2025"
```

The engine recognizes common column names for the vendor, provider, or recipient; amount; date; record ID; category; and source URL. Include a source URL for each record where possible so findings can be traced back to the original data.

The optional `--entity-json` file contains structured public-records lookup findings with `registration_date`, `sources_checked`, `exclusions`, `awards`, and `affiliates`. See `examples/sample_a_entity_lookup.json` for the format. You can also run the engine with only `--entity-json`. The engine itself analyzes the files you provide; it does not perform live public-records lookups.

Each run writes four files to the output directory:

- `<subject>_evidence_workbook.xlsx` — eight-tab evidence workbook with live formulas.
- `<subject>_lead_memo.md` — findings memo and draft records request.
- `<subject>_lead_memo.docx` — Word version of the memo.
- `<subject>_summary.json` — machine-readable results.

Keep real investigation inputs and outputs outside version control. The default `outputs/` directory is ignored by Git.

## Five Guarded Checks

1. **Peer-group and concentration outliers.** Compares entities with their peers using robust median absolute deviation and interquartile-range scores, and checks spending concentration and year-over-year increases of three times or more. Requires at least 20 rows and 5 distinct entities.
2. **Benford's Law.** Tests first-digit conformity using mean absolute deviation and a chi-square test. Requires at least 100 positive amounts.
3. **Threshold splitting, duplicates, and round numbers.** Looks for amounts just below common procurement thresholds, exact duplicate payment candidates, and round-dollar amounts. Requires at least 20 rows.
4. **Synthetic-pattern screening.** Checks variation, digit and trailing-cent patterns, and weekend billing. Requires at least 30 rows; the weekend check requires at least 30 dated rows.
5. **Entity, exclusion, and affiliation cross-check.** Checks supplied entity records for exclusions, awards after exclusion, shared addresses or officers, and large awards to newly registered entities. Requires an entity-lookup JSON file.

When a check lacks sufficient data, the engine reports `HELD BACK - INSUFFICIENT DATA`.

## Examples

All files in [examples/](examples/README.md) are **synthetic**. They cover municipal procurement, healthcare provider triage, and nonprofit grant and Form 990 review. The organizations, people, and records in them are fictional.

## Validation

```bash
python tests/run_validation.py
```

The suite runs three synthetic cases: anomalous procurement, a clean baseline, and a 12-row sample that tests the minimum-sample guardrails. It uses LibreOffice to verify that workbook formulas calculate without errors. Generated validation files are written to `sample_outputs/validation/` and ignored by Git.

## Records Requests

Every generated records request is a draft for review. The requester must choose the applicable federal, state, or local law, narrow the scope, and set a fee limit. The user approves the exact text, recipient, and fees before anything is sent.

## Optional offline organization review

Use a second environment if you want name comparison. The standard installation and scoring rules stay unchanged. Tested with Python 3.12. PyICU may require a C++ compiler, ICU development headers and pkg-config.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-review.txt
python engine/screen_public_data.py --review-organizations \
  --input examples/sample_a_municipal_procurement.csv \
  --subject "Example" --outdir outputs/review-1
python -m unittest discover -s tests
```

Use a new output directory for each run. Supply a public UTF-8 CSV with unique nonblank record IDs and organization names. This mode uses the screening engine's recognized columns. For custom headers run `python engine/review_organizations.py --input FILE.csv --id-column ID --name-column COMPANY --out ../review.json` instead.

The separate organization review JSON links source rows to distinct [FollowTheMoney](https://github.com/opensanctions/followthemoney) labels. It records the input SHA-256 and leaves every payment intact. [Nomenklatura](https://github.com/opensanctions/nomenklatura) LogicV2 compares pairs of distinct names, with a limit of 200 labels per file. Splitting a file misses cross-file pairs. The 0.70 threshold is uncalibrated. A suggested pair only warrants checking independent identifiers. Similarity cannot establish identity or misconduct. This report never changes the workbook, findings or tier.

Only use public organizational spending records. Keep original inputs and plaintext reports private. No account, external data or network lookup is needed during review.

## License

[MIT License](LICENSE)

## Disclaimer

These findings are statistical flags and public-records leads for further review, not proof of fraud or wrongdoing, and do not constitute legal advice.
