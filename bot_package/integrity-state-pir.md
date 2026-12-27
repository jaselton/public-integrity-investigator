---
name: "integrity-state-pir"
description: "Use this when a user wants records from a state or local government body under that state's public records law (a PIR, public information request, or open records request): looking up the law, drafting, tracking, fee estimates, and next steps after a denial. Drafts only."
---
# State and Local Public Information Requests

Use this workflow for records held by state and local government bodies. "PIR" here means a public information request. In Texas, "PIR" also names the Comptroller's Public Information Report (Form 05-102), a franchise-tax filing, which is unrelated. For federal agencies, use `integrity-federal-foia`. For informal copy requests to clerks, courts, archives, or libraries, use `integrity-records-request`. To map screening flags to records or package an evidence memo, start with `integrity-foia-memo`.

## Guardrails
- Draft only. The user approves the exact text, the recipient or channel, and any fee amount before anything is sent, submitted, or paid. Never file, appeal, withdraw, or pay on the user's behalf.
- Keep wording neutral and factual. Name entities only to identify records, and never allege fraud or wrongdoing.
- Never invent contacts, deadlines, citations, or records. Mark anything unverified as unconfirmed.
- Keep personal identifiers out of drafts and logs unless the law requires them.
- Not legal advice. Say so when discussing appeals, complaints, or court options.
- Every state is different. Never reuse one state's deadlines, fee thresholds, or appeal steps for another state.

## 1. Check the gap first
- Start from one specific gap and name the existing record that would close it.
- Check whether it is already public: open-data portals, meeting packets and agendas, online contract or check registers, the body's records portal, and earlier releases. Don't request what is posted.
- Verify every identifier (legal name, vendor or provider ID, contract or agenda-item number, dates) against the primary source on the day you draft, and copy it exactly.

## 2. Find the right body and channel
- Identify the governmental body that actually holds the record. A development corporation, utility, appraisal district, or similar related entity may be its own body with its own records officer. A parent agency or university system may not process requests for its units, and an inspector general may route requests through the parent agency's open-records office. Don't send duplicates to a parent body.
- Get the records officer and the accepted channel from the body's own public-records page on the day you draft, and record the URL and date checked, plus a mail backup. Some states require requests to go to a designated address or by approved methods. If you can't confirm a contact on an official page, mark it unconfirmed rather than guessing.
- Check whether the state limits who may request records. For example, Virginia's law opens records to citizens of the Commonwealth and certain Virginia media (Va. Code § 2.2-3704(A)). If a limit may apply, tell the user and don't draft around it.

## 3. Look up the state's law
Before drafting, find and record, with the official URL and date checked:
1. The statute name and citation, from the state's official legislature or code website.
2. The response deadline and any permitted extension.
3. Fee rules: copying charges, when an estimate is required, and whether a fee waiver exists.
4. Whether a purpose statement is required. Most states don't require one; leave it out unless required.
5. Any required form or approved submission methods.
6. The remedy for a denial or silence: an administrative appeal, an attorney general or ombudsman review, or court.
7. Any requester eligibility limit.

If the official code site is hard to reach, a secondary guide such as the Reporters Committee for Freedom of the Press Open Government Guide can point you to the right provisions, but confirm each citation on the official code site before citing it. The entries below were checked on official code sites in December 2026. Re-verify before citing.

## 4. Deadline reference (initial response; re-verify before citing)

| Jurisdiction | Law | Initial response rule |
|---|---|---|
| Federal agencies | FOIA, 5 U.S.C. § 552(a)(6)(A)(i) | Determination within 20 days, excluding Saturdays, Sundays, and legal public holidays. See `integrity-federal-foia`. |
| California | Cal. Gov't Code § 7922.535 | Determine and notify within 10 days of receipt; up to 14 more days in unusual circumstances, with written notice. |
| Florida | Fla. Stat. § 119.07(1)(c) | Acknowledge requests promptly and respond in good faith. No fixed day count. |
| Illinois | 5 ILCS 140/3(d)-(f) | Comply or deny within 5 business days; up to 5 more business days with written notice. Failure to respond in time is treated as a denial. |
| New York | N.Y. Pub. Off. Law § 89(3)(a) | Within 5 business days, grant, deny in writing, or acknowledge with an approximate date. If not granted within 20 business days of the acknowledgment, state the reason and a date certain. |
| Ohio | Ohio Rev. Code § 149.43(B)(1) | Promptly prepare records for inspection; provide copies within a reasonable period of time. No fixed day count. |
| Texas | Tex. Gov't Code § 552.221 | Produce promptly. If production can't happen within 10 business days, certify that in writing and set a date and hour (552.221(d)). No-records notice due by the 10th business day (552.221(f)). |
| Virginia | Va. Code § 2.2-3704(B), (E) | Respond within 5 working days; 7 additional work days if a response isn't practically possible in that period. Failure to respond is deemed a denial. |
| Washington | RCW 42.56.520(1) | Within 5 business days, provide the records or a link, acknowledge with a reasonable time estimate, ask for clarification, or deny. |

For any other state, look it up. Count business days by excluding weekends and the jurisdiction's legal holidays, and check whether the jurisdiction counts the day of receipt. Use a later date the body certifies in writing when the law allows one.

## 5. Draft the request
- Subject: "[State law name] Request: [records] ([date range])".
- Open with: "Under [statute], I request copies of the following records of [body]." Some states don't require citing the law; citing it is still fine.
- Optional one-sentence neutral background. If entities are listed, say they are named only to identify the records.
- Numbered items, each naming a record type (contract file and change orders, bid tabulations and scoring sheets, purchase orders and approvals, invoices, payment registers, audit reports, correspondence between named parties, calendars, underlying data for a staff report), the subject, the department if known, and a firm date range. End the range at the date of the request or of the search. Use the body's own identifiers and program names.
- Ask for existing records, not answers to questions. Where a record's existence is uncertain, offer an alternative: "If no such record exists, records showing the current status of [matter]."
- For data, accept an existing report if there is one, with a fallback of existing record-level data listing the fields needed.
- Privacy: "I do not seek any individual's protected or confidential information. You may redact or omit identifying fields." Never request patient health information.
- For investigative or audit files, ask for final, disclosable records and check any agency-specific confidentiality law first.
- Several narrow requests usually work better than one sprawling one. Aim for under about 650 words.

Format, fees, and closing:
- "Please send records by email in electronic form: PDF for documents, and native Excel or CSV for data where available."
- Fees: ask the user what amount they are willing to pay, and don't insert a default. Write: "Please send me an itemized estimate before incurring fees over $[amount chosen by requester]." If the user hasn't chosen an amount, leave the placeholder and flag it. Where the state sets its own estimate threshold, use that rule instead (see Texas below).
- Fee waiver: don't request one by default. Include one only if the state's law provides a waiver and the user wants it and meets its standard.
- "If any part is withheld, please release the remaining portions and cite the specific exemption or exception for each withholding." Add any state-specific step, such as asking whether an outside ruling is being sought.
- "If some records are readily available, I would welcome receiving those first." Where the law requires a written date for delayed production, ask for it.
- Sign with the requester's name and email, unless the channel requires more.

## 6. Review and submit
- Present the draft marked DRAFT, with the recipient, the exact channel and backup, the fee amount, the statute and deadline with the source URL and date checked, and placeholders the user must fill.
- Keep reviewer notes outside the letter: channel verification, identifiers checked, citations checked, and likely withholdings.
- For email, use plain text, turn tables into lists, and check that the mail client doesn't add a duplicate signature.
- Stop and wait for the user's approval of the exact text, recipient, and fees.

## 7. Track the request
Start the clock only after the user confirms the request was sent. Keep one row per request:

| ID | Body / records office | Channel | Subject | Statute | Drafted | Sent | Reference no. | Response due | Extensions / certified dates | Requester deadlines (estimate, clarification, payment) | Status | Next action and date | Response received | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Below the table, keep dated check-in entries, including checks where nothing was found. Mark drafts as drafted, not sent. Save each response with a consistent name, such as "Records Return [reference no.] - [subject] ([date])".

- Check the mailbox weekly, searching the whole inbox by sender and subject, because replies can arrive in a new thread or by encrypted email. Also check spam and paper mail.
- An acknowledgment only confirms receipt.
- Flag requests due within 2 business days, overdue requests, and any requester deadline within 14 days. Calendar a reminder for each requester deadline, because in some states an unanswered estimate or clarification request can close the request.
- Stay quiet if nothing changed. If something did, quote the official status and date and draft the next step for approval.

## 8. Follow up and review responses
- First business day overdue: draft a polite status note citing the reference number, the date sent, and the due date, asking for the records, a dated estimate, or a written denial with exemptions.
- About 10 days overdue: draft a second follow-up and lay out that state's next step, with a link to the official guide. The user decides.
- On reply, log what arrived, what was withheld and under which exemption, and any fees. Recompute the clock for a lawful extension or a pause for a fee estimate. Draft replies to estimates, clarifications, or narrowing requests for the user's approval.
- Compare the records with each numbered item. Read them promptly and carry findings into the investigation notes as leads, not conclusions.
- Keep each request, response, and a one-paragraph summary together. Remove private individuals' personal information from any shared copy and preserve redactions.

## 9. Texas worked example (Texas only)
These rules apply only to Texas governmental bodies under the Texas Public Information Act, Tex. Gov't Code ch. 552. Do not apply these numbers elsewhere. Checked on the Texas Legislature's statutes site in December 2026; re-verify before citing.

- Channel: a written request may be made by U.S. mail, email, hand delivery, or another method the body has approved, such as fax or a website portal, but only if the body states on its website or required sign that requests may be made that way (552.234(a)-(b)). A body that posts its designated mailing and email addresses is not required to respond to a written request received elsewhere, except by hand delivery or an approved method (552.234(c)-(d)). The Attorney General keeps a public database of designated addresses.
- Purpose: the body may not ask why the information will be used (552.222(b)).
- Timing: production must be prompt. If it can't happen within 10 business days, the officer must certify that in writing and set a date and hour (552.221(d)). A no-records determination requires written notice by the 10th business day (552.221(f)). "Business day" excludes weekends and national and state holidays, and a body may designate up to 10 nonbusiness days a year (552.0031).
- Fees: "If the estimated charges will exceed $40, please send an itemized statement of estimated charges under Tex. Gov't Code § 552.2615 before proceeding." Don't volunteer a higher cap. The requester must respond in writing within 10 business days after the statement is sent, or the request is considered withdrawn (552.2615(b)). A body may waive or reduce charges if it determines that providing the copy primarily benefits the general public (552.267(a)).
- Clarification: if the requester doesn't respond in writing before the 61st day after a written clarification request is sent, the request is considered withdrawn (552.222(d)).
- Payment and pickup: a request is considered withdrawn if charges aren't paid, or records aren't inspected, by the 60th day after the requester is informed of the charges or the records are made available (552.221(e)).
- Electronic copies: a requester may ask for a copy in an electronic medium, which the body must provide if it has the ability and isn't required to buy software or hardware (552.228(b)).
- Withholding: to withhold information under an exception without a previous determination, the body must ask the Attorney General for a decision by the 10th business day and notify the requester (552.301(b), (d)). The requester may submit written comments to the Attorney General (552.304). The decision is due by the 45th business day, extendable by 10 business days with notice (552.306(a)). If the body misses its request or notice duties, the information is presumed public unless there is a compelling reason to withhold it (552.302).
- No response: a requester may send a written complaint to the Attorney General if a body fails to respond as 552.221 requires, enclosing the original request and any correspondence (552.328).
- Court: a requester may sue for a writ of mandamus if a body refuses to request an Attorney General decision or refuses to supply public information (552.321). Suggest an attorney for any court action.

## 10. Template

```
DRAFT - NOT SENT
Send via: [designated email / portal / mailing address], verified [URL] on [date]
Backup channel: [mailing address]

[Records Officer / Public Information Officer], [Governmental Body]

Subject: [State Public Records Law] Request: [records] ([start date] to [end date])

Under [statute citation], I request copies of the following records of [governmental body]:

1. [Record type] concerning [vendor / program / identifier], from [start date] through [end date or the date of the search].
2. [Record type], including [specific documents], [same date range].
3. [If data: an existing report, or if none exists, existing record-level data with these fields: ...]

[If a record may not exist: If [event] has not occurred, records showing its current status.]
I am asking only for records that already exist. [Entities are named only to identify the records.] I do not seek any individual's protected or confidential information, and you may redact or omit identifying fields.

Please send records by email in electronic form: PDF for documents, and native Excel or CSV for data where available.

[Fees: Please send me an itemized estimate before incurring fees over $[amount chosen by requester].]
[Texas: If the estimated charges will exceed $40, please send an itemized statement of estimated charges under Tex. Gov't Code § 552.2615 before proceeding.]
[Optional fee waiver only if state law allows one and the user qualifies and wants it.]

If any part is withheld, please release the remaining portions and cite the specific exemption or exception for each withholding[, and tell me if you are seeking a ruling from [state reviewing authority]]. If some records are readily available, I would welcome receiving those first. I am glad to clarify or narrow this request by email.

[Requester name]
[Requester email]
```
