---
name: running-job-pipeline
description: Runs the full student job pipeline on Workday - collects new postings on your campus, screens eligibility, tailors resumes, fills applications to Review, asks for approval, submits, updates the Excel tracker, drafts follow-ups and refreshes the widget. Use when the user says "daily check", "run the pipeline", "any new jobs", "apply to jobs", or when a scheduled run starts.
---

# Running the job pipeline

Critical rules first (they survive context compaction):
- Submit only with approval for that item, or when `profile/approval_mode.json` has autopilot true.
- Check the Workday login yourself before asking the user to sign in. Never type a password.
- Only tabs Claude opened. Close finished tabs with `tools/apply/cleanup.py`.
- All decisions as buttons, "Q n of N", short sentences.

## Checklist
Copy and tick:
- [ ] 1. Read `profile/applicant_profile.md`, `profile/approval_mode.json`, last 30 lines of `docs/learnings.md`
- [ ] 2. Login check: `.venv/bin/python tools/wd.py url` then `tools/wd.py text 600`
- [ ] 3. Collect: `.venv/bin/python tools/collect.py`
- [ ] 4. Screen every new Req ID; add rows to the tracker
- [ ] 5. Shortlist decision with the user (buttons)
- [ ] 6. Tailor each kept job (/tailoring-resumes)
- [ ] 7. Fill each application to Review (/applying-on-workday), closest deadline first
- [ ] 8. Approval per application, then submit
- [ ] 9. Tracker update, follow-up email (/following-up-by-email), widget (/syncing-widget)
- [ ] 10. Save `data/last_job_check.json` {"at", "result"}; log lessons
- [ ] 11. End-of-run health check (below), automatically, then one short table to the user

## 11. End-of-run health check (every run, once it is all set; no need to be asked)
1. `.venv/bin/python tools/end_check.py <Req IDs touched this run>`: sign-in, Chrome, tracker rows (Submitted → Applied Date, Follow-up Date = +10 days, Resume File; Skipped → Skip Reason), resume PDF + DOCX, spec, gap notes, no-contact rule, open actions, last job check
2. Outlook (Claude's own tab, list only): each Submitted job has a draft to a verified person unless the posting forbids contact; nothing is [Scheduled]; no empty "(No subject)" scratch drafts
3. Live mode: only the live-mode task exists; on while signed in, off when signed out; no run stuck on "needs input"
4. Widget: `db_get widget/state` shows the right mode, the new "Jobs checked" time and result, the same open actions as `data/widget_actions.json`, no stale alerts
5. Tabs closed (`tools/apply/cleanup.py`)
Fix what failed, then report: ✅ All good, or each issue and its fix. Add any new failure type here.

## 2. Login check
Signed in = a myworkday URL with normal page text. Signed out = Microsoft or Okta sign-in page, "Internal Server Error", or "session expired".
If signed out: stop, push "🔐 LOGIN NEEDED: Workday signed out, paused at <ReqID>. Sign in to the automation Chrome." with the link, add a LOGIN action to `data/widget_actions.json`, and wait.
If Chrome isn't running on port 9222, start it with the command in CLAUDE.md and ask the user to sign in once.

## 4. Screening
Read only the job's qualifications, not the whole page (grep eligibility words first).
Skip reasons, exact words: work-study only · over 20 hrs/week · undergrad only · missing required qualification (put it in Notes) · requires license/certification the user lacks · start date before <earliest start> · already applied · closed · user chose to skip.
- Titles containing "Undergraduate" are undergrad-only.
- Weak fit but eligible → Status New, Notes start "Weak fit, your call:".
- Closing within 3 days → Notes start "URGENT:".
- Look for non-Workday links (Microsoft Forms) in the posting and put them in Notes.
Tracker: `.venv/bin/python tools/tracker.py add '{"Job Title": "...", "Req ID": "R...", "Department": "...", "Location": "<campus>", "Pay": "...", "Posted": "YYYY-MM-DD", "Closes": "YYYY-MM-DD", "Status": "New", "Posting URL": "..."}'`

## 5. Shortlist
One button question per weak-fit job (Apply / Skip). Clear fits go ahead without asking.
Mode per job: CAMPUS for typical student jobs (desk, proctor, rec, events); NO-PROJECT for professional-style roles (analyst, research, lab, TA).

## 7. Queue order
Closest deadline first. Blank Closes → check the live posting's "Posting End Date"; none (rolling) → oldest posting first.

## 8. Approval
When an application reaches Review, set Status "Ready for your Submit" and ask:
"Q n of N: <Role> (<ReqID>) is on Review. Submit?" with options in this order:
Approve & submit / I'll check first / Skip this job / Autopilot.
- Approve → `.venv/bin/python tools/apply/submit.py "<exact job title>"`, confirm the "submitted" page.
- Autopilot → submit, set `"autopilot": true` in `profile/approval_mode.json`, and stop asking until the user turns it off. List every auto-submit in the summary.
- If the user is away, push "🔴 APPROVE & SUBMIT: <Role> (<ReqID>) is on Review." first.

## 9. After submit
`tools/tracker.py update <ReqID> '{"Status": "Submitted", "Applied Date": "<today>", "Follow-up Date": "<today+10>", "Resume File": "<name>.pdf"}'`
Then the follow-up email and the widget.

## 10. Summary
One line: what was submitted (mark autopilot ones), what is waiting on the user. Notifications only for a login wall, an approval, or a job closing within 24 hours with an action open.

## If something is missing
A question you can't answer from the profile (references, essays, unknown facts) → ask once with buttons, save the answer to `profile/applicant_profile.md`, reuse it.
