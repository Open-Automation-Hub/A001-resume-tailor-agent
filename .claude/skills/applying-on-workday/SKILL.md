---
name: applying-on-workday
description: Fills one Workday student job application up to the Review page with the tailored resume and the user's standard answers, then submits only after approval. Use when a job has a resume ready, when the user says "apply to R123456", or when the pipeline reaches the fill step.
---

# Applying on Workday

Never submit inside this skill without approval (see /running-job-pipeline step 8).

## Steps
- [ ] 1. Login check: `.venv/bin/python tools/wd.py url`
- [ ] 2. `tools/apply/run.sh <ReqID> [--extra]` (`--extra` also uploads profile/attachments/*.pdf, e.g. certificates, when the posting wants all proof in Workday): opens the posting in a new tab, uploads the PDF, fixes My Experience, answers Application Questions, Voluntary Disclosures and Self Identify, stops at Review
- [ ] 3. Read the output. Each step prints "→ <page name>". The last line should show the Review page with the resume file name
- [ ] 4. Any step failed or a new question appeared → handle it by hand with `tools/wd.py form` / `mclick` / `fill`, save the new answer to `profile/applicant_profile.md`
- [ ] 5. Status "Ready for your Submit", ask for approval
- [ ] 6. Approved → `.venv/bin/python tools/apply/submit.py "<exact job title>"`; it refuses unless exactly one matching Review tab exists
- [ ] 7. `tools/apply/cleanup.py` closes finished tabs

## What each script does
| Script | Page | Reads |
| --- | --- | --- |
| open.py | posting → Apply | data/jds/_index.json |
| fill_experience.py | My Experience | profile/workday_profile.json + data/specs/<ReqID>.json |
| apply/questions.py, apply/date.py | Application Questions | profile.json: student_id, student_id_label, program, expected_graduation, campus, work_study, worked_at_postsecondary |
| apply/disclosures.py, apply/consent.py | Voluntary Disclosures | profile.json → eeo |
| apply/selfid.py, apply/selfid_box.py | Self Identify | profile.json: name, eeo.disability_label_starts_with |
| apply/submit.py | Review → Submit | exact job title |

## Selectors that work (Workday changes rarely, but check here first when a step breaks)
- Next: `button[data-automation-id="wd-CommandButton_next"]`, real mouse click (`wd.py mclick`)
- Apply: `button[data-automation-id="label"][aria-label^="Apply"]`
- Application Questions dropdowns: fieldSetBody → decorationWrapper → `[role=option]`
- Voluntary Disclosures dropdowns: `li:has(label)` → `[data-automation-id=selectWidget]`
- Terms checkbox: the last checkbox on the page; click its box
- Self Identify disability: click the label text, not the input
- Dates: click the month box, then type the digits with a small delay
- Resume upload: `input[type="file"]`

## Gotchas
- Workday's resume parser garbles work entries; fill_experience.py rewrites them every time.
- "Engineering Management" and some other majors aren't in Workday's Field of Study list; leave it blank (optional).
- disclosures.py stops with the list of real options when a profile eeo value doesn't match. Copy the exact text into profile.json.
- Work in a new tab per application. Scripts pick the newest /apply/ tab.
- Weekly Workday maintenance: Friday 11 PM–2 AM PT.
