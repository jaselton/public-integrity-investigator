---
name: "integrity-foia-memo"
description: "Use this when a user wants to turn statistical flags or public-records gaps into a targeted records request, or package findings into a source-cited evidence memo. Maps flags to records and routes to integrity-federal-foia, integrity-state-pir, or integrity-records-request."
---
# Targeted Records Requests & Evidence-Memo Workflow

Use this workflow when a user wants to turn statistical flags or public-records gaps into a clean, narrow records request, or package verified findings into a source-cited evidence memo. This skill maps flags to records and packages the memo. For the full request workflow, use the matching skill:
- **Federal agency records**: `integrity-federal-foia` (includes first-party Privacy Act requests).
- **State or local government records** under a state public-records law: `integrity-state-pir`.
- **Informal copy requests** to clerks, recorders, courts, vital-records offices, archives, or libraries (deeds, probate, court files, corporate and property records): `integrity-records-request`.

## 1. Identify Exact Data Gaps First
Never draft a broad "fishing expedition" request (broad requests trigger delays and high fees). First check whether the record is already public. Then map each open statistical flag to the narrowest primary document that resolves it:
- **Threshold-Splitting Flag** -> Purchase orders, requisition approvals, and competitive-bid waiver memos for the named vendor within the exact flagged date window.
- **Duplicate Payment Candidate** -> Itemized AP check/ACH register, invoice copies, and credit-memo/void logs for the exact duplicate dates and amounts.
- **Period-over-Period Surge / Concentration** -> Executed contract + amendments/change orders, sole-source justification memo, and deliverable/inspection sign-offs.
- **Ownership / Affiliation Lead** -> Standard vendor conflict-of-interest disclosure forms, W-9 entity type / authorized-official signature pages (redacting TIN/SSN), and subcontractor lists. Deeds, corporate filings, and court or probate files may be available through `integrity-records-request`.
- **Healthcare / Program Integrity Lead** -> State Medicaid/program audit reports, corrective action plans, or public licensing inspection reports (never request PHI/HIPAA-protected patient records).

## 2. Select the Right Custodian & Route
- **Federal agencies**: Freedom of Information Act (5 U.S.C. § 552), submitted through the channel on the agency's own FOIA page or FOIA.gov. The agency's FOIA Public Liaison helps with delays and disputes but is not the office that receives requests. The initial determination is due within 20 days, excluding Saturdays, Sundays, and legal public holidays. Continue with `integrity-federal-foia`.
- **State & local agencies**: the applicable state public-records statute, for example the Texas Public Information Act (Tex. Gov't Code Ch. 552), the California Public Records Act (Cal. Gov't Code § 7920.000 et seq.), Florida's public records law (Fla. Stat. Ch. 119), or New York's Freedom of Information Law (N.Y. Pub. Off. Law Art. 6). Address the body's designated records officer through its designated channel. Continue with `integrity-state-pir`.
- **Clerks, courts, recorders, archives, libraries**: continue with `integrity-records-request`.
- Verify the custodian, channel, statute, and deadlines on official sources on the day you draft.

## 3. Drafting Checklist
Every draft request must include:
1. **Specific scope**: Named vendor/program, exact date range, and 2–4 numbered, narrowly tailored record categories, phrased as existing records rather than questions.
2. **Electronic format**: Request electronic delivery by email or portal, with PDF for documents and native CSV or XLSX for data where available.
3. **Fees**: Ask for an itemized estimate before fees exceed an amount the user chooses; do not insert a default amount. Where the jurisdiction sets its own estimate rule (for example, Texas Gov't Code § 552.2615 for charges over $40), use that rule.
4. **Fee waiver**: Do not include a waiver request by default. Add one only if the applicable law provides a waiver and the user wants it and can meet its standard, with a short factual explanation.
5. **Severability & redaction note**: Acknowledge standard redactions (e.g., personal SSNs, bank account numbers, HIPAA PHI) and request release of all segregable non-exempt portions.
6. **Neutral tone**: No allegations; name entities only to identify records.

If the findings memo was generated with a built-in request draft, review that draft against this checklist and the matching skill before presenting it. In particular, remove any fee-waiver sentence the user did not ask for and any placeholder statute or custodian.

## 4. Packaging & Tracking
- Pair the draft request with a one-page **Evidence Citation Table** (Claim | Source URL / Record ID | Date Verified | Label: `Statistical Flag` or `Public-Records Lead`).
- Mark the request DRAFT and present it with the recipient, channel, fee amount, and placeholders for the user to complete. The user approves the exact text, recipient, and fees before anything is sent or submitted; never submit a request on the user's behalf.
- Track the request using the log and follow-up steps in the matching skill.
- Always include: *"These findings are statistical flags and public-records leads for further review, not proof of fraud or wrongdoing, and do not constitute legal advice."*
