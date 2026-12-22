# Learnings (generic)

Lessons about Workday, Outlook, Microsoft Forms and the process that apply to every user. Newest at the bottom. Personal lessons go in `profile/learnings.md`.

## Workday
- 2026-12-18 · Signs out after ~30 min idle. An expired session shows "Internal Server Error" on Next. Finish an application in one sitting.
- 2026-12-18 · The global search box doesn't clear with fill(). Navigate Career Hub → Student Employment → Find Student Jobs instead.
- 2026-12-18 · Job details include Req ID, Time Type, "Posting End Date" (some postings have none) and "Pay Range:".
- 2026-12-18 · Posting text lists other jobs under "Similar Jobs". Ignore those lines when grepping.
- 2026-12-18 · Titles containing "Undergraduate" are undergrad-only.
- 2026-12-18 · Weekly maintenance: Friday 11 PM–2 AM PT.
- 2026-12-18 · Token tip: grep eligibility words first, then read only the Qualifications of unclear postings (about 80% fewer tokens).
- 2026-12-19 · The Apply button ignores synthetic clicks. Use a real mouse click (wd.py mclick).
- 2026-12-19 · The resume parser garbles work entries. fill_experience.py rewrites jobs and education from profile/workday_profile.json.
- 2026-12-19 · Some postings need an extra Microsoft Form. Pull non-Workday links from each posting at collect time into Notes.
- 2026-12-19 · Some Campus Rec postings forbid emailing the hiring team. Check "Additional Information" before any outreach.
- 2026-12-19 · run.sh fills a standard application end to end in one call.

- 2026-12-20 · Opening the Workday page while signed out starts the Duo flow. To check sign-in, make one background request with the browser's cookies and redirects off: signed out = a ~400-byte page that redirects to /authgwy/.../login.htmld (tools/health.py).

## Resumes
- 2026-12-19 · PDF-first: HTML → headless Chrome → PDF (~2 s). DOCX converted from the PDF with pdf2docx, storage only. Driving Microsoft Word hung on dialogs; never launch it.
- 2026-12-19 · Install pdf2docx with `--only-binary=:all:`, or pip compiles OpenCV for about an hour.
- 2026-12-19 · Truth checks catch small additions ("weekly", "time-sensitive", a skill not in the master file). Diff every bullet and skill.

## Outlook web
- 2026-12-19 · Compose deeplink ignores cc. The first file input only inserts images; attach via Insert → Attach file → Browse this computer.
- 2026-12-19 · Directory search by name picks the first match, sometimes the wrong person. Verify the real address via the hover card.
- 2026-12-19 · The school directory listed two entries per person: "First Last / last.f@" (student) and "Last, First / f.last@" (staff). Use staff for hiring contacts.
- 2026-12-19 · Delete a draft by hovering its row → Delete. The Delete key does nothing.
- 2026-12-19 · Opening scheduled drafts reverted them to plain drafts. Verify before scheduling; afterwards only read the "[Scheduled]" list label.
- 2026-12-19 · The Drafts list is virtualized. Scroll in small steps to find lower rows.

## Microsoft Forms
- 2026-12-19 · Usually already signed in inside the automation Chrome. Text fields are `[data-automation-id=textInput]` in page order; choice values have trailing spaces; "Yes" answers can reveal new questions.

## Working with the user
- Buttons for every decision, one question each, "Q n of N". Short sentences.
- Check the login yourself before asking the user to sign in.
- Give a direct link for every manual step.
- 2026-12-21 · A guessed f.last@ address belonged to a different person with the same last name. Look the full name up in the directory first (tools/find_contact.py).
- 2026-12-21 · Every run now ends with an automatic health check (tools/end_check.py + Outlook, live mode, widget). Catches missing tracker dates, files and stray drafts before the user sees them.
- 2026-12-22 · Public repo kept school-neutral: school, student ID label, campus and Workday links come from profile.json, not code.
