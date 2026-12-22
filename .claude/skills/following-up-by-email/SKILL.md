---
name: following-up-by-email
description: Drafts a short follow-up email in Outlook web to the verified hiring contact for each submitted job and re-reads it. Drafts only; the user sends them. Use after every submitted application, or when the user asks to follow up or email a hiring manager.
---

# Following up by email

Rule: follow-ups are DRAFTS ONLY. The user checks Drafts (e.g. each morning) and sends by hand. Never schedule or send.

## Checklist
- [ ] 1. `.venv/bin/python tools/no_contact.py <ReqID>`. NO_CONTACT → make no draft; put extra proof in the Workday upload instead (`tools/apply/run.sh <ReqID> --extra`). Tell the user
- [ ] 2. Find the hiring contact in the posting (named contact, else the supervisory org manager)
- [ ] 3. Verify the person: `.venv/bin/python tools/find_contact.py "<First Last>"` must show exactly one EXACT match. None or several → skip and ask the user. Never guess `f.last@` (two people can share a last name)
- [ ] 4. Add an entry to `data/followups.json`: name, verified email, role (with Req ID), files (resume PDF names), fit (one true sentence from the master file)
- [ ] 5. `.venv/bin/python tools/followup_drafts.py "<First Last>"` → each line must say CHECK OK
- [ ] 6. Fix anything that failed (address, signature count, greeting). Leave the draft in Drafts and list it for the user

## Rules and why
- Hiring teams have asked applicants not to email; respect the posting's "Additional Information".
- Re-read every draft after saving: directory search can pick the wrong person, and signatures can double.
- Two jobs with the same contact → one email, "positions", both resumes attached.
- Only Claude's own tabs. Delete a draft by opening it and clicking Discard.

## Outlook web notes
- Compose deeplink: `/mail/deeplink/compose?subject=&body=` (cc is ignored; type it in the Cc box)
- To field: `div[aria-label="To"][contenteditable="true"]`; typing a name shows directory suggestions (`[role="option"]`)
- Real address: hover `[aria-label="To"] [data-lpc-hover-target-id]` and read the card
- Attach: Insert tab → Attach file → Browse this computer
- A scheduled draft opened in the reading pane shows "Cancel send", which turns it back into a draft
