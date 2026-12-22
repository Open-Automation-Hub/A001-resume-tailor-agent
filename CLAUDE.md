# Resume Tailor Agent

Finds student jobs on your school's Workday (your campus), tailors a one-page resume per job, fills each application up to the Review page, and submits only after the user approves. Tracks everything in a local Excel file and shows status in a Claude artifact widget.

## First run
If `profile/profile.json` does not exist, run /setting-up-profile before anything else.

## Commands
- `./setup.sh`: create .venv, install packages, copy profile.example/ to profile/, create data/tracker.xlsx
- Automation Chrome (user signs in here, never with Claude typing passwords):
  `open -na "Google Chrome" --args --remote-debugging-port=9222 --user-data-dir="$HOME/.workday-chrome" "<workday_home from profile/profile.json>"`
- `.venv/bin/python tools/wd.py url`: check Workday login and current page
- `.venv/bin/python tools/tracker.py show [STATUS]`: tracker rows

## Workflows
- Full run (collect → screen → tailor → fill → approve → submit → follow-up): /running-job-pipeline
- Resume for one job: /tailoring-resumes
- Fill one application: /applying-on-workday
- Extra Microsoft Form in a posting: /filling-ms-forms
- Follow-up email to the hiring contact: /following-up-by-email
- Refresh the widget: /syncing-widget

## Hard rules
- Never submit an application or form without the user's approval for that one item, unless `profile/approval_mode.json` has `"autopilot": true`.
- Never send or schedule an email. Follow-ups are drafts to a verified contact, re-read, left for the user to send (see /following-up-by-email). No draft when the posting forbids contact.
- Never type a password. Check the login yourself (`tools/wd.py url`) before asking the user to sign in.
- Only touch Chrome tabs Claude opened. Never the user's own Outlook or other tabs.
- Resume facts come only from `profile/master_resume_knowledge.md`. Never output `[VERIFY]` or `[DO NOT USE]` items. Never invent skills, numbers or answers.
- Everything in `profile/`, `data/` and `resumes/` is personal. It is gitignored; never commit it, never paste it into an external service.
- Ask every decision with buttons (AskUserQuestion), one question per item, labeled "Q n of N". Keep messages short.

## Conventions
- Dates are ISO (2026-12-19) in the tracker and notes.
- Queue order: closest deadline first; no deadline → oldest posting first.
- Resume files: `<First>_<Last>_Resume_<Department>_<Role>.pdf`, underscores, no special characters.
- Scripts print one line per item. Never dump whole pages into the chat.

## Where to look
- Current status and next steps: `docs/HANDOFF.md`
- Why things are set up this way: `docs/decisions.md`
- Workday, Outlook and Forms quirks: `docs/learnings.md`
- Setup for a new user: `docs/SETUP.md`

## Self-learning
After any user input (correction, preference, new fact):
1. Fact about the user → `profile/applicant_profile.md` or `profile/master_resume_knowledge.md`.
2. Change to how the work is done → the matching skill.
3. One dated line in `docs/learnings.md` (generic lessons) or `profile/learnings.md` (personal ones).

## Gotchas
- Workday ignores synthetic clicks. Use real mouse clicks (`tools/wd.py mclick`).
- Workday signs out after ~30 min idle. Finish an application in one sitting.
- School directories often list two entries per person, and people share last names. Verify a hiring contact with `tools/find_contact.py "First Last"` (one exact match); never guess `f.last@`.
