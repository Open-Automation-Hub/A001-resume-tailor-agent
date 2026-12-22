# Decisions

Newest first. One entry per decision.

## 2026-12-19: Public repo with all personal data local
- Context: share the agent with other students and show it on a resume.
- Decision: public GitHub repo. Personal data lives in gitignored `profile/`, `data/`, `resumes/`. A PreToolUse hook blocks commits or pushes while any of those are tracked; `git add -f` is denied.
- Alternatives: private repo with invites.
- Revisit if: the repo ever needs to hold real resumes or answers.

## 2026-12-19: Local Excel tracker instead of Smartsheet
- Context: new users shouldn't need a Smartsheet account or API token.
- Decision: `data/tracker.xlsx` via openpyxl (`tools/tracker.py`), same columns and statuses as the original Smartsheet.
- Alternatives: Smartsheet (needs a token), Google Sheets (needs OAuth).
- Revisit if: several people need to see one tracker live.

## 2026-12-19: Follow-ups scheduled for 9 AM the next day
- Context: the original user wanted every application followed up fast, without email mistakes.
- Decision: draft → re-read (real address, one signature) → schedule next day 9:00, weekends included. Never open after scheduling.
- Revisit if: hiring contacts react badly to weekend emails.

## 2026-12-19: Approval before every submit, with Autopilot as the last option
- Context: the user wants control but sometimes no interruptions.
- Decision: buttons Approve & submit / I'll check first / Skip this job / Autopilot. Autopilot stays on until the user turns it off (`profile/approval_mode.json`).

## 2026-12-19: PDF-first resumes, no Microsoft Word
- Context: scripting Word hung on dialogs and took up to 20 minutes.
- Decision: HTML → headless Chrome → PDF; pdf2docx makes a storage DOCX.

## 2026-12-19: Widget as a Claude artifact
- Context: Some organization accounts can't use native Claude widgets.
- Decision: a pinned artifact reading one database document (`widget/state`), refreshed by Claude after changes and hourly.

## 2026-12-18: Playwright over CDP to a separate Chrome profile
- Context: Workday needs the user's own SSO login; Claude must never handle passwords.
- Decision: the user signs in once in a dedicated Chrome (`~/.workday-chrome`, port 9222). Scripts only use tabs they open.

## 2026-12-21: Follow-ups are drafts only
- Context: hiring teams replied asking not to be emailed, and a guessed address reached the wrong person.
- Decision: no scheduling or sending. Check the posting (tools/no_contact.py), verify the person (tools/find_contact.py), draft, re-read, leave in Drafts for the user. Extra proof (certificates) goes in the Workday upload (run.sh --extra).
- Replaces: 2026-12-19 "Follow-ups scheduled for 9 AM the next day".

## 2026-12-22: No school or employer names in the public repo
- Context: the repo is public; naming one school or employer ties it to the author's school and job.
- Decision: school, student ID label, campus and Workday links live in `profile/profile.json`. Docs and examples use "Example University". Older commits are kept as they are.
