# Resume Tailor Agent

An AI agent built on [Claude Code](https://claude.com/claude-code) that applies to university student jobs on Workday. It finds new postings on your campus, screens them against your eligibility, writes a truthful one-page resume for each job, fills the application up to the Review page, and submits **only after you approve**. Then it drafts a follow-up email to the hiring contact for you to send.

On its first real day it submitted 13 applications and 2 interest forms, each with its own tailored resume, and drafted 8 follow-up emails.

## How it works

```mermaid
flowchart LR
    A[Collect<br/>Workday postings] --> B[Screen<br/>eligibility rules]
    B --> C{You pick<br/>weak fits}
    C --> D[Tailor resume<br/>PDF, 1 page]
    D --> E[Fill application<br/>to Review]
    E --> F{You approve}
    F -->|Approve| G[Submit]
    F -->|Autopilot| G
    G --> H[Tracker + follow-up<br/>email draft]
    H --> I[Status widget]
```

| Stage | What happens | Built with |
| --- | --- | --- |
| Collect | Reads every student posting on your campus, saves the full text | Playwright over Chrome DevTools Protocol |
| Screen | Skips work-study-only, undergrad-only, over-hours and closed jobs, with a reason | Rules in your profile |
| Tailor | Picks and reframes only facts from your master resume file, then a truth check | HTML → headless Chrome → PDF (+ DOCX copy) |
| Fill | Upload, work history, application questions, disclosures, self-ID | Workday selectors, real mouse clicks |
| Approve | One button per application: Approve & submit / I'll check first / Skip / Autopilot | Claude Code questions |
| Follow up | Check the posting allows contact → verify the person in the directory → Outlook draft → re-read → you send it | Outlook web automation |
| Track | One row per job with status and dates | Local Excel (openpyxl) |
| Widget | Queue, what's waiting on you, usage, next run | Claude artifact + database |

## Safety by design
- **You approve every submit** unless you switch on Autopilot, and you can switch it off any time.
- **No passwords.** You sign in once in a separate Chrome window; Claude only checks whether you're signed in.
- **No invented facts.** Resume content comes only from your own master file; unconfirmed items are never used.
- **Your data stays on your Mac.** `profile/`, `data/` and `resumes/` are gitignored, and a Claude Code hook blocks any commit or push while they're tracked.
- **Only its own tabs.** It never touches your personal Outlook or other tabs.

## Quick start
Needs a Mac, Google Chrome, Python 3 and the Claude desktop app.

```bash
git clone https://github.com/Open-Automation-Hub/A001-resume-tailor-agent.git
```

Open the folder in Claude Code and say **"Set me up"**. Claude installs everything, reads your resume, and asks a few button questions (including your school's Workday links). Full guide: [docs/SETUP.md](docs/SETUP.md).

Works with any school that posts student jobs on Workday.

## Project structure
```text
CLAUDE.md                 always-on rules for Claude
.claude/skills/           the procedures (SOPs) Claude follows
  running-job-pipeline/   the full run, end to end
  tailoring-resumes/      truthful one-page resumes
  applying-on-workday/    fill to Review, submit after approval
  filling-ms-forms/       extra interest forms
  following-up-by-email/  verify contact, draft, re-read (you send)
  syncing-widget/         status widget
  setting-up-profile/     onboarding a new user
.claude/settings.json     permissions and hooks (enforced)
tools/                    Python scripts the skills call
profile.example/          templates for your private profile/
examples/                 sample resume spec and PDF (fictional person)
docs/                     setup guide, handoff, decisions, learnings
```

See a generated resume: [examples/sample_resume.pdf](examples/sample_resume.pdf) (fictional person).

## Limits
- Tested on one school's Workday and Outlook web. Application questions differ by school: their labels live in `tools/apply/questions.py` and your profile.
- Workday can change its page layout; selectors live in one skill so they're quick to fix.
- Scheduled runs need the Claude app open and the Mac awake.

## Author
Kalp Patel

MIT License.
