---
name: setting-up-profile
description: Sets up this job agent for a new student - installs packages, interviews them with button questions, fills profile/ from their resume, starts the automation Chrome, and runs a first test. Use on first run, when profile/profile.json is missing, or when someone says "set me up", "onboard me", or "new user".
---

# Setting up a new user

Everything collected here is personal. It stays in `profile/` (gitignored) on this computer only.

## Checklist
- [ ] 1. `./setup.sh` (creates .venv, installs packages, copies profile.example/ to profile/, creates data/tracker.xlsx)
- [ ] 2. Ask for their current resume (PDF or DOCX path). Read it
- [ ] 3. Fill `profile/master_resume_knowledge.md` from the resume. Mark anything unclear `[VERIFY]` and ask about it
- [ ] 4. Interview with buttons, one question each, "Q n of N" (list below). Write answers to `profile/profile.json` and `profile/applicant_profile.md`
- [ ] 5. Fill `profile/workday_profile.json` (jobs and education, dates as MM/YYYY), matching the resume order
- [ ] 6. Start the automation Chrome (command in CLAUDE.md). The user signs in to Workday and Outlook there themself, once. Then check with `tools/wd.py url`
- [ ] 7. Test: `.venv/bin/python tools/collect.py` and build one resume with /tailoring-resumes
- [ ] 8. Optional: widget (/syncing-widget "First time") and the scheduled runs in `docs/scheduled-tasks.md`
- [ ] 9. Show the user a short summary of what was saved and what is still `[VERIFY]`

## Interview questions (buttons where possible)
1. School name, student ID (typed) and the ID's label on Workday forms (e.g. "Student ID")
1b. Workday links: their school's Workday home page and "Find Student Jobs" page (they paste both; save as workday_home and workday_jobs_url)
1c. Campus to search (typed, or blank for all)
2. Program and expected graduation date (MM/DD/YYYY)
3. Work authorization (F-1 / US citizen or permanent resident / other) → sets the hours cap and work-study rules
4. Federal Work-Study (Yes / No)
5. Max hours per week (10 / 15 / 20)
6. Earliest start date
7. Availability (weekdays after class / evenings / weekends; pick all that apply)
8. Worked at a college or university before (Yes / No)
9. Self-identification answers: offer "I do not wish to answer" first. The exact Workday wording gets confirmed on the first application (disclosures.py prints the real options if one doesn't match)
10. Approval style: ask before every submit (recommended) / autopilot
11. Signature lines for emails (name, program, phone)

## Rules
- Never ask for or store passwords.
- Never invent resume facts. If the resume is thin, keep it thin and say what would help.
- Phone, student ID and email stay in `profile/` only.
