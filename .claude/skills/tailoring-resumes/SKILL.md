---
name: tailoring-resumes
description: Builds a truthful one-page resume tailored to one job posting, as a PDF (headless Chrome) plus a DOCX copy, from the user's master resume knowledge. Use when the user asks for a resume for a job, when a job reaches the tailoring step of the pipeline, or mentions a Req ID that needs a resume.
---

# Tailoring a resume

## Inputs
- Job text: `data/jds/<ReqID>.md` (read only duties and qualifications)
- Facts: `profile/master_resume_knowledge.md` (the only source of resume content)
- Mode: CAMPUS (typical student job) or NO-PROJECT (professional-style role). PROJECT mode only with the user's OK.

## Checklist
- [ ] 1. Write `data/gap_notes/<ReqID>.md`: 3–5 lines on what the supervisor screens for and where the user is short
- [ ] 2. Write `data/specs/<ReqID>.json` (format: `examples/sample_spec.json`)
- [ ] 3. Truth check every bullet and skill against the master file (see Rules); fix and repeat until clean
- [ ] 4. `.venv/bin/python tools/build_resume.py data/specs/<ReqID>.json` → must print "1 page(s)"
- [ ] 5. Look at the PDF once
- [ ] 6. `tools/tracker.py update <ReqID> '{"Status": "Resume ready", "Mode": "CAMPUS", "Resume File": "<name>.pdf"}'`

## Rules
- Reframing verbs toward the job's words is fine. Adding frequencies, adjectives, tools, numbers or facts that aren't in the master file is not. (A truth check once caught "weekly" and "time-sensitive" slipping in.)
- Skills lines get the same check as bullets.
- Never output `[VERIFY]` or `[DO NOT USE]` items.
- Exactly one page. Fill freed space with real master bullets, never filler. No summary section.
- CAMPUS mode: drop the projects section unless a project proves a skill the job asks for. Order: EDUCATION, EXPERIENCE, LEADERSHIP & ACTIVITIES, SKILLS. Current campus job first. Lead with people-facing, reliable, procedure-following work; cut deep technical jargon a campus supervisor won't value; keep real numbers.
- NO-PROJECT mode: reorder and reframe existing experience and projects; no invented projects.
- Name: `<First>_<Last>_Resume_<Department>_<Role>`, underscores only.
- The PDF is the real file. The DOCX is converted from it for storage only. Microsoft Word is never opened.

## Spec format
`{"name": "...", "sections": [{"heading": "EDUCATION", "entries": [{"parts": ["School", "Degree"], "extra": "GPA: x", "date": "..."}]}, {"heading": "EXPERIENCE", "entries": [{"parts": ["Company", "Title"], "date": "...", "sub": "City", "bullets": ["..."]}]}, {"heading": "SKILLS", "skills": [["Label", "a, b, c"]]}]}`
The EXPERIENCE entry order must match `spec_index` in `profile/workday_profile.json` (those bullets fill Workday's role descriptions).

## If something is missing
The job needs something not in the master file → write it in the gap note and tell the user. Don't guess.
