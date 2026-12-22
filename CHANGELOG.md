# Changelog

Newest first. Versions follow [Semantic Versioning](https://semver.org): vMAJOR.MINOR.PATCH.

## v1.0.3 (2026-12-22)

### Fixed
- `.gitignore` now also ignores token, key and credential files, so your own tokens and API keys can't be committed by mistake.

## v1.0.2 (2026-12-22)

### Changed
- Repo renamed to A001-resume-tailor-agent (project code A001). Old links redirect.

## v1.0.1 (2026-12-22)

### Changed
- The repo moved to the Open-Automation-Hub organization. Clone links updated; old links redirect.
- Works with any school on Workday: school, student ID label, campus and Workday links come from your profile.

## v1.0.0 (2026-12-22)

First tagged release.

### Added
- Claude Code skills and tools for student jobs on Workday: find, screen, tailor a one-page resume, fill the application up to Review. Submit only after approval.
- Status widget with an alert bar, a refresh button and a health check.
- Live mode: runs every 15 minutes while signed in to Workday and pauses itself at sign-out.
- Follow-ups as drafts only, to a verified contact, respecting no-contact postings. Optional extra uploads.
- An automatic health check at the end of every run.

### Changed
- Renamed the project to Resume Tailor Agent.
- Job checks run on demand instead of on a timer (no timed sync, no Check now button).
