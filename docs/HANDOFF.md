# Handoff: Resume Tailor Agent

Last updated: 2026-12-19 by Kalp Patel (with Claude)

## Status
Generalized from a working personal setup that submitted 13 Workday applications and 2 Microsoft Forms in one day, with follow-up emails scheduled. This repo version reads every personal value from `profile/` and tracks jobs in a local Excel file. Offline parts (tracker, widget feed, resume builder) are tested with sample data. The Workday, Forms and Outlook steps are unchanged from the working setup but not yet re-run against this repo layout.

## Done recently
- 2026-12-19: repo created; personal values moved to `profile/`; Smartsheet replaced by `data/tracker.xlsx`; 7 skills; guard hook against committing personal files.

## Next
1. First new user runs /setting-up-profile and one full pipeline pass; fix anything the new layout broke (owner: first user + Claude).
2. Confirm the exact Workday wording of the "I do not wish to answer" self-identification options and update `profile.example/profile.json`.
3. Add a Google Sheets tracker option if someone asks for it.

## Blocked / waiting on
- Nothing.

## Contacts
| Role | Name | How to reach | Owns |
| --- | --- | --- | --- |
| Maintainer | Kalp Patel | GitHub @kalp1patel | Repo, skills |

## Gotchas
- See CLAUDE.md Gotchas and `docs/learnings.md`.

## Links
- Repo: https://github.com/Open-Automation-Hub/A001-resume-tailor-agent
