# Setup guide (new user, about 30 minutes)

For any student whose school posts jobs on Workday, on a Mac. You don't need to code. Claude does the work; you answer questions with buttons and sign in to your own accounts.

## What you need
- A Mac with **Google Chrome** and **Python 3** (check: open Terminal, type `python3 --version`)
- The **Claude desktop app** with Claude Code (Code tab). A school Claude account works
- Your school login (for Workday and Outlook). You type it yourself; Claude never sees it
- Your current resume (PDF or Word)

## Steps
1. **Get the code.** In Terminal:
   ```bash
   git clone https://github.com/Open-Automation-Hub/A001-resume-tailor-agent.git ~/resume-tailor-agent
   ```
2. **Open it in Claude.** Claude desktop app → Code tab → choose the folder `resume-tailor-agent`.
3. **Say:** `Set me up` (or type `/setting-up-profile`). Claude will:
   - run `./setup.sh` (installs everything, creates your private `profile/` folder and `data/tracker.xlsx`)
   - ask for your resume and read it
   - ask about 10 quick button questions (school, student ID, Workday links, graduation, hours, availability…)
   - open a separate Chrome window for the automation
4. **Sign in** to Workday and Outlook in that Chrome window. Once. Claude checks it before every run.
5. **Say:** `Run the pipeline`. Claude finds student jobs on your campus, asks which to apply to, builds a resume for each, fills each application, and asks **you** before submitting.

## Optional
- **Status widget** inside Claude: say `Create my widget`.
- **Live mode** (sign in, then send `check`; it runs every 15 minutes until Workday signs you out): say `Set up the scheduled runs` (prompts are in `docs/scheduled-tasks.md`). They only run while the Claude app is open and the Mac is awake.

## Your data
Everything personal lives in `profile/`, `data/` and `resumes/` on your Mac. Git ignores those folders, and a guard blocks committing them. Nothing personal goes to GitHub.

## Daily use
| You want | Say |
| --- | --- |
| New jobs and applications | `Run the pipeline` |
| A resume for one job | `Make a resume for R123456` |
| Check status | `What's waiting on me?` or open `data/tracker.xlsx` |
| Turn off autopilot | `Autopilot off` |

## If something breaks
- "Login needed": sign in again in the automation Chrome window, then say `continue`.
- Chrome closed: say `start the automation Chrome`.
- A Workday question Claude doesn't know: it asks you once and remembers.
