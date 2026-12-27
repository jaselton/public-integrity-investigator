---
name: integrity-quick-screen
description: 60-second public-records triage workflow across free official government and public endpoints (SAM.gov exclusions, USAspending, HHS-OIG LEIE, NPPES, ProPublica 990s, SEC EDGAR, and state corporate registries). Returns a crisp, screenshot-friendly flag summary and recommends whether a deep investigation is warranted.
---

# 60-Second Public-Records Quick Screen

Use this workflow when a user drops an entity name, contractor, healthcare provider NPI, nonprofit EIN, or street address and wants a fast public-records triage before building a full 8-tab Excel evidence workbook and FOIA package.

## 1. Free Official Public Endpoints to Check (Adapt to Entity Type)
Check only the sources that apply to the subject—never fabricate a lookup if a source is unreachable (mark it `UNCHECKED`):
- **Federal Exclusions (All Entities & Officers)**:
  - SAM.gov Exclusions: `https://sam.gov/search/`
  - HHS-OIG LEIE (healthcare providers & authorized officials): `https://oig.hhs.gov/exclusions/exclusions_list.asp`
  - HHS-OIG Corporate Integrity Agreements (CIAs): `https://oig.hhs.gov/compliance/corporate-integrity-agreements/`
- **Federal Awards & Grants**:
  - USAspending.gov (prime awards, subawards, recipient profile): `https://www.usaspending.gov`
- **Healthcare Providers (when NPI or medical entity)**:
  - CMS NPPES Registry API: `https://npiregistry.cms.hhs.gov/api/?version=2.1` (check enumeration date, last update staleness, taxonomy, authorized official, and other entities at the exact same street address)
  - CMS Public Data / Care Compare / Part B & Post-Acute utilization benchmarks
- **Nonprofits (when 501(c) or EIN)**:
  - ProPublica Nonprofit Explorer (IRS Form 990s): `https://projects.propublica.org/nonprofits/` (revenue trajectory, government grant share, officer compensation, Schedule L/R related-party transactions)
- **Corporate Registration & Ownership**:
  - State Secretary of State business search (or OpenCorporates) for formation date, active/dissolved status, registered agent, and officer names
  - SEC EDGAR (`https://www.sec.gov/edgar/searchedgar/companysearch`) for public issuers

## 2. Rigor Rules (Prevent False Positives)
- **Context is not proof**: A virtual office, thin website, stale registry record, or high award concentration alone is supporting context, never standalone evidence of wrongdoing.
- **High-priority leads worth flagging**:
  - Active SAM.gov or HHS-OIG LEIE exclusion for the entity or an authorized official (especially any award post-dating the exclusion).
  - Entity listed as dissolved/inactive while still receiving public awards or billing.
  - Brand-new (<180 days) or long-dormant registration suddenly drawing large public awards (>= $250k).
  - 3+ distinct award-receiving entities sharing the same officer/authorized official or non-registered-agent street address.
  - Prior False Claims Act, DOJ, or OIG enforcement settlements.

## 3. Crisp Shareable Output Format
Keep the quick screen to one tight, scannable reply:
1. **Headline Verdict**: One-sentence triage status (`ELEVATED REVIEW`, `TARGETED REVIEW`, or `BASELINE CLEAR`).
2. **Public-Records Snapshot Table**: Source Checked | Status | Key Finding | Direct Reference/URL.
3. **Top 3–5 Public-Records Leads / Open Questions** (each labeled `Public-Records Lead` or `Context`).
4. **Next Step**: Ask if they want to run the **Full Deep Investigation** (8-tab live-formula Excel evidence workbook + Word/Markdown findings memo + targeted FOIA/PIA request draft) or drop in a spending/billing CSV/XLSX.

Always close with: *"These findings are statistical flags and public-records leads for further review, not proof of fraud or wrongdoing, and do not constitute legal advice."*
