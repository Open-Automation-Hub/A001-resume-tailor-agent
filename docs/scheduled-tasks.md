# Scheduled runs (Claude desktop app)

Create these from Claude Code ("Set up the scheduled runs") or the app's Scheduled section. They run only while the app is open and the Mac is awake. Paste the folder's full path where it says `<REPO>`.

## Live mode (how job checks start)
Nothing runs while you're signed out, so no usage is spent overnight.
1. Sign in to Workday in the automation Chrome.
2. Send **check** in your main Claude Code session. Claude runs the job check right away and turns on the live-mode task.
3. Live mode, every 15 minutes: refreshes the widget (status, alerts, usage) and runs the job check again when the last one is an hour old. Approvals still come to you as buttons.
4. When Workday signs you out, the task marks the widget "Paused", sends one notification and switches itself off.

## The live-mode task, every 15 minutes (starts paused)
- Cron: `*/15 * * * *`. Save it in Auto mode so it never stops at a permission prompt.
- Prompt:

```text
Work in <REPO>. Live mode for session <MAIN_SESSION_ID>.
Run tools/health.py. If Workday is signed out or Chrome is closed: write the widget with --mode paused, send one notification with the sign-in link, pause this task (update_scheduled_task enabled false), stop.
If signed in: when data/last_job_check.json is missing or 60+ minutes old, run /running-job-pipeline end to end (approvals before every submit unless autopilot), then save {"at","result"} to that file.
Then run /syncing-widget "Refresh" with --mode live --job-check <at> '<result>'. Reply with one line.
```

When you send **check**, Claude also switches this task back on.

A run marked Succeeded only ended normally. Open the run's transcript to confirm the work was done.
