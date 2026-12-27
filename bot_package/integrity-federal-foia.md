---
name: "integrity-federal-foia"
description: "Use this when a user wants records from a U.S. federal agency under FOIA: drafting the request, preparing submission, tracking deadlines, reviewing the response, drafting an appeal, or requesting their own records under the Privacy Act. Drafts only."
---
# Federal FOIA Requests

Use this workflow to take a federal records need from a gap check through drafting, submission prep, tracking, response review, and appeals. For state or local bodies, use `integrity-state-pir`. For informal copy requests to clerks, courts, archives, or libraries, use `integrity-records-request`. To map screening flags to records or package an evidence memo, start with `integrity-foia-memo`.

## Guardrails
- Draft only. The user approves the exact text, the recipient or portal, and any fee amount before anything is submitted, sent, or paid. Never file, appeal, withdraw, or pay on the user's behalf.
- Keep wording neutral and factual. Name entities only to identify records, and never allege fraud or wrongdoing.
- Never invent tracking numbers, dates, contacts, citations, or records. Mark anything unverified as unconfirmed.
- Leave SSNs, dates of birth, and other sensitive identifiers out of drafts, logs, and notes. The requester enters them only where a first-party request requires identity verification.
- Not legal advice. Say so when discussing appeals or litigation.
- Statute references below were checked against the U.S. Code (GovInfo, 2024 edition) and FOIA.gov in December 2026. Re-verify each citation, deadline, and fee rule on an official source (uscode.house.gov, govinfo.gov, FOIA.gov, or justice.gov/oip) before citing it to the user, and check the agency's own FOIA regulations.

## 1. Check the gap first
- Start from one specific gap: the question a record would answer. Name the existing record that would close it.
- Check whether it is already public: the agency's FOIA Library or reading room, records released three or more times (posted under 5 U.S.C. § 552(a)(2)(D)), published datasets, annual FOIA logs, and FOIA.gov. Don't request what is posted.
- Confirm the holder is a federal agency. For FOIA, "agency" covers executive departments, military departments, government corporations, other executive-branch establishments, and independent regulatory agencies (5 U.S.C. § 552(f)(1)). State and local bodies fall under state public-records law; use `integrity-state-pir`.
- Verify every identifier (legal name, UEI, NPI, award or contract number, dates) against the primary source on the day you draft, and copy it exactly.
- Check the agency's records retention schedule if you can find it. Short-retention records may already be destroyed, which helps you judge a later no-records response.

## 2. Find the right component and channel
- Identify the component that actually holds the records, such as a bureau, regional office, or Office of Inspector General. A request goes to the component designated in the agency's regulations.
- Get the submission channel from the agency's own FOIA page on the day you draft, and record the URL and date checked. FOIA.gov links to each agency's process. Some agencies accept portal submissions only. If two official pages disagree, use the channel both list, or mark it unconfirmed.
- Note the agency's FOIA Public Liaison, who helps resolve delays and disputes.
- Don't send the same request through several channels.
- Sequencing: under Executive Order 12600, agencies generally notify a business before releasing its confidential commercial information, which can add time. If that matters, consider whether state or local records would answer the question first.

## 3. Draft the request
- Open with: "Under the Freedom of Information Act, 5 U.S.C. § 552, I request copies of the following records."
- Ask for existing records, not answers to questions. Phrase each item as a record type, such as a contract, report, audit, log, or correspondence.
- Number each item. Give the office, subject, record types, and a firm date range. End the range at the date of the request or the date of the search, because a request does not cover future records. Use the agency's program names or acronyms plus "or equivalent."
- For data, accept an existing report if there is one, with a fallback of existing record-level data listing the fields needed.
- Say what may be redacted or left out, such as personal identifiers, to narrow the search and reduce delay.
- Split unrelated subjects or components into separate requests so one complex item doesn't hold up the rest.
- Leave out purpose, argument, and accusation. Purpose matters only for a fee-category claim, a fee waiver, or expedited processing.
- Keep it short. Check the portal's character limit and keep a full letter plus a short version if needed.

## 4. Format, fees, and processing
- Format: agencies must provide a record in any form or format requested if it is readily reproducible in that form (5 U.S.C. § 552(a)(3)(B)). Ask for electronic delivery, with PDF for documents and native spreadsheet or CSV for data where available.
- Fee category: state it honestly. Commercial-use requesters may be charged search, duplication, and review. Educational or noncommercial scientific institutions and representatives of the news media are charged duplication only. All other requesters may be charged search and duplication (5 U.S.C. § 552(a)(4)(A)(ii)). Outside commercial use, no fee is charged for the first two hours of search time or the first 100 pages of duplication (5 U.S.C. § 552(a)(4)(A)(iv)).
- Fee cap: ask the user what amount they are willing to pay. Don't insert a default. Write: "I agree to pay fees up to $[amount chosen by requester]. Please contact me with an estimate before exceeding that amount." If the user has not chosen an amount, leave the placeholder and flag it for them.
- Fee waiver: do not request one by default. Include a waiver request only if the user wants it and can show that disclosure "is likely to contribute significantly to public understanding of the operations or activities of the government and is not primarily in the commercial interest of the requester" (5 U.S.C. § 552(a)(4)(A)(iii)). If so, add a short, factual explanation addressing both parts. Inability to pay is not a basis for a waiver.
- Expedited processing: request it only if the user meets the "compelling need" standard, meaning an imminent threat to someone's life or physical safety, or, for a person primarily engaged in disseminating information, urgency to inform the public about actual or alleged federal government activity. It requires a statement certified as true and correct. The agency must decide within 10 days (5 U.S.C. § 552(a)(6)(E)).
- Closing: ask for all reasonably segregable portions and the exemption for each withholding, and offer to clarify by email.

## 5. First-party requests (the user's own records)
- If the user wants records about themselves, ask for processing under both FOIA (5 U.S.C. § 552) and the Privacy Act (5 U.S.C. § 552a). The Privacy Act gives individuals access to records about themselves held in an agency's system of records (5 U.S.C. § 552a(d)(1)), and an agency may not use a FOIA exemption to withhold a record the individual can access under the Privacy Act, or the reverse (5 U.S.C. § 552a(t)).
- Look up the agency's published Privacy Act system-of-records notices and name the relevant systems.
- The requester must verify identity, usually with a notarized statement or a statement signed under penalty of perjury (see 28 U.S.C. § 1746), or the Department of Justice Certification of Identity, Form DOJ-361, if the agency accepts it. Leave those fields blank for the requester to complete. Follow the agency's own identity rules.
- Records about another living person generally require that person's written authorization or proof of death.

## 6. Prepare for submission
- Present the draft marked DRAFT, with the recipient, the exact channel and any backup, the fee amount, and a list of placeholders the user must fill.
- Keep reviewer notes outside the letter: channel verification, identifiers checked, citations checked, and likely withholdings.
- For email, use plain text and check that the mail client doesn't add a duplicate signature. Send attachments as PDFs.
- Stop and wait for the user's approval of the exact text, recipient, and fees.

## 7. Track the request
After the user confirms it was filed, save the exact submitted text, the confirmation, the tracking number, and the filing date. Record any internal file number the office assigns later.

Keep one row per request:

| ID | Agency / component | Subject | Tracking no. | Internal file no. | Filed (date, method) | Acknowledged | Track (simple/complex) | Determination due | Extensions | Est. completion / queue | Contact | Status | Next action and date | Appeal deadline | Draft or filed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Below the table, keep dated check-in entries, including checks where nothing was found. Mark drafts as drafted, not filed, and list a draft only if the file is saved. Save each agency letter or release with a consistent name, such as "FOIA Return [tracking no.] - [subject] ([date])". Keep tracking numbers private.

Deadlines (verify before relying on them):
- Determination: within 20 days, excluding Saturdays, Sundays, and legal public holidays, after receipt (5 U.S.C. § 552(a)(6)(A)(i)). The clock starts when the proper component receives the request, and no later than 10 days after any designated component receives it (5 U.S.C. § 552(a)(6)(A)).
- Tolling: the agency may toll the 20 days once while waiting for information it reasonably requested, and as needed to clarify fee issues (5 U.S.C. § 552(a)(6)(A)).
- Unusual circumstances: up to 10 more working days by written notice. If it needs longer, the agency must offer the requester a chance to narrow the request or agree to another time frame, and point to its FOIA Public Liaison (5 U.S.C. § 552(a)(6)(B)). An extension notice is not a determination.
- Late responses: if the agency misses the time limits, it generally may not charge search fees, or duplication fees for educational, noncommercial scientific, and news-media requesters, subject to exceptions (5 U.S.C. § 552(a)(4)(A)(viii)).
- Agencies assign a tracking number to requests that will take longer than 10 days and must provide status information by phone or online (5 U.S.C. § 552(a)(7)).
- Complex requests can take many months. Don't hold other work for one; plan to supplement later.

Requester-side deadlines are the urgent ones. Answer clarification, fee, or identity requests promptly, because an unanswered request can lead the agency to close the file. Calendar each one with a reminder several days ahead. If a deadline may slip, draft a note asking for more time.

## 8. Follow up
- Check the portal and the mailbox tied to the portal account, including spam, weekly. Search the whole inbox by sender and subject, because replies can arrive in a new thread, from a new tracking system, or by encrypted email. Check paper mail too.
- Compare with the last saved state. Stay quiet if nothing changed. If something did, quote the official status and date, say what the agency is asking for, and draft the next step for approval.
- Portal labels can be stale. If a label has no explanation, check email and draft a question to the officer.
- If the portal login fails, ask the user to reconnect rather than reporting no change.
- After the due date passes, draft a short status request with the tracking number, filing date, due date, what hasn't arrived, and a request for status and an estimated completion date.
- If there is no answer, suggest contacting the named officer, then the FOIA Public Liaison, then OGIS mediation. For a phone call, get the user's approval and prepare a short script with the tracking numbers and dates. Log who answered and what they said.
- Never close, withdraw, or file anything from a tracking check.

## 9. Review the response
- Compare what came back with each numbered item.
- Check the exemptions cited, whether redactions are marked, and whether the agency applied the foreseeable-harm standard: information may be withheld only if the agency reasonably foresees harm to an interest protected by an exemption or disclosure is prohibited by law (5 U.S.C. § 552(a)(8)).
- For missing records, draft an informal question asking what was searched and whether a retention schedule applied. If the search was adequate and the records were lawfully destroyed, an appeal is unlikely to help.
- Calendar the appeal deadline from the letter even if no appeal is planned.
- Secure download links expire. Save releases promptly, and keep any passphrase out of logs.

## 10. Appeals
- Before appealing, suggest contacting the FOIA professional handling the request or the FOIA Public Liaison.
- The appeal goes to the head of the agency within the period stated in the determination letter, which must be at least 90 days after the adverse determination (5 U.S.C. § 552(a)(6)(A)(i)(III)). Use the address and method in the letter.
- Include the tracking number, the original request, the determination, the specific grounds (withholding or exemption, inadequate search, fee category or waiver denial, no-records response), and the relief sought. Enclose copies and keep proof of delivery.
- If no determination arrived within the time limits, the requester is deemed to have exhausted administrative remedies (5 U.S.C. § 552(a)(6)(C)(i)). An administrative appeal is still a lower-cost option. Ask the appeals office to direct a prompt determination, release segregable records, or issue a written response describing the search. As a conservative practice, draft it promptly after the missed due date and check the agency's rules.
- The agency has 20 days, excluding Saturdays, Sundays, and legal public holidays, to decide an appeal (5 U.S.C. § 552(a)(6)(A)(ii)).
- An appeal sent outside the portal may not show there, and a delivery receipt is not an acknowledgment. Draft a follow-up if none arrives within a couple of weeks.
- OGIS offers free mediation as an alternative or in addition to an appeal. If an appeal is denied or overdue, judicial review in federal district court is the next step; suggest consulting an attorney.

## 11. Template

```
DRAFT - NOT SUBMITTED
Submit via: [agency portal / FOIA.gov link / address], verified [URL] on [date]
Backup channel: [if any]

[Agency FOIA Office / Component]

Subject: Freedom of Information Act Request: [records] ([start date] to [end date])

Under the Freedom of Information Act, 5 U.S.C. § 552, I request copies of the following records of [agency/component]:

1. [Record type] concerning [subject / identifier], from [start date] through [end date or the date of the search].
2. [Record type], including [specific documents], [same date range].
3. [If data: an existing report, or if none exists, existing record-level data with these fields: ...]

I am asking only for records that already exist. [Entities are named only to identify the records.] You may redact personal identifiers such as Social Security numbers and bank account numbers.

Please send records electronically: PDF for documents, and native spreadsheet or CSV for data where available.

I am a [fee category] requester. I agree to pay fees up to $[amount chosen by requester]. Please contact me with an estimate before exceeding that amount.
[Optional, only if the user qualifies and wants it: fee-waiver explanation addressing both parts of 5 U.S.C. § 552(a)(4)(A)(iii).]
[Optional, only if the compelling-need standard is met: expedited-processing request with certified statement.]
[First-party only: Please process this request under both FOIA and the Privacy Act, 5 U.S.C. § 552a. The records may be in [system of records]. Identity verification is attached / will be provided as your office requires.]

If any portion is withheld, please release all reasonably segregable portions and identify the exemption for each withholding. I am glad to clarify or narrow this request by email. If some records are ready sooner, I would welcome receiving those first.

[Requester name]
[Requester email]
```

## Appeal template

```
DRAFT - NOT SUBMITTED
To: [Appeal authority and address from the determination letter]

Subject: FOIA Appeal: [tracking number]

I appeal the [date] determination on FOIA request [tracking number], submitted on [date]. Copies of the request and the determination are enclosed.

Grounds: [withholding or exemption challenged, and why the foreseeable-harm standard or segregability was not met / search inadequate / fee category or waiver / no-records response / no determination by the due date of [date]].

Relief sought: [release of withheld records or segregable portions / a new search / correction of fee category or grant of waiver / a prompt determination].

[Requester name]
[Requester email]
```
