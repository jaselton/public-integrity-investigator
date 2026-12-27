# Synthetic Examples

**All data in this folder is synthetic.** Every organization, person, address, identifier, transaction, exclusion, and grant is fictional. These files are for demonstration only and do not describe real entities or verified public records. Links use the reserved `example.org` domain.

Run the commands below from the repository root with the virtual environment activated.

## Sample A — Municipal Procurement Audit

- `sample_a_municipal_procurement.csv`: 130-row municipal facilities spending ledger containing purchases clustered just below $25,000, duplicate invoices, and a vendor whose spending increases more than sixfold.
- `sample_a_entity_lookup.json`: fictional entity records, including a simulated SAM.gov exclusion.

```bash
python engine/screen_public_data.py \
  --input examples/sample_a_municipal_procurement.csv \
  --entity-json examples/sample_a_entity_lookup.json \
  --outdir outputs/sample_a \
  --subject "SYNTHETIC Sample A - Municipal Procurement"
```

## Sample B — Healthcare Provider & Billing Triage

`sample_b_healthcare_provider.json` contains simulated NPPES, HHS-OIG LEIE, SAM.gov, and CMS utilization records for a fictional provider. Read it to practice a healthcare triage without making live lookups.

```bash
python engine/screen_public_data.py \
  --entity-json examples/sample_b_healthcare_provider.json \
  --outdir outputs/sample_b \
  --subject "SYNTHETIC Sample B - Healthcare Provider"
```

## Sample C — Nonprofit Grant & 990 Integrity Check

`sample_c_nonprofit_grants.json` contains simulated grants and IRS Form 990 figures for a fictional nonprofit, including grant concentration, executive compensation, and a related-party transaction.

```bash
python engine/screen_public_data.py \
  --entity-json examples/sample_c_nonprofit_grants.json \
  --outdir outputs/sample_c \
  --subject "SYNTHETIC Sample C - Nonprofit Grants"
```

Samples B and C are primarily manual triage exercises. Running the engine on either file alone performs the entity check; the transaction-based statistical tests are held back because no spending table is supplied.

## Disclaimer

These findings are statistical flags and public-records leads for further review, not proof of fraud or wrongdoing, and do not constitute legal advice.
