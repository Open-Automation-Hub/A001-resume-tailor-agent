---
name: syncing-widget
description: Refreshes the job status widget (a Claude artifact) with the job queue, actions waiting on the user and Claude usage, or creates the widget the first time. Use after any tracker change, when the user asks about the widget, or on the hourly sync.
---

# Syncing the widget

The widget is `tools/widget/index.html`, published as the user's own Claude artifact. It reads one database document, `widget/state`, and updates the moment that document changes. Countdowns (usage reset, next auto run) tick on their own every minute.

Alert bar: a red bar and a "● N alerts" label show when Workday needs sign-in, the automation Chrome is closed, Remote Control is off. Otherwise the label says "● All good". The widget shows the state from the last job check ("Updated <time>"); the refresh button re-reads that saved data.

## First time
1. Publish `tools/widget/index.html` as a new artifact (publish_files, title "Job pipeline"). Declare its database with `claude-artifacts:declare_capabilities` (read `claude-artifacts:describe_capabilities` first), rule: path `widget`, read `view`, write `owner`.
2. Save the slug in `profile/profile.json` → `widget_artifact_slug`. Pin the artifact.
3. Live mode updates the widget every 15 minutes while you're signed in and marks it Paused at sign-out (`--mode live|paused`, `--job-check AT RESULT`). See docs/scheduled-tasks.md.

## Refresh
1. Usage: `ccd_session_mgmt:get_usage` → 5-hour window percentUsed and resetsAt (skip if unavailable)
2. Remote Control: `ccd_session_mgmt:get_session` with the user's main session id → `remoteControlState` (RC). Skip if unknown
3. Health: `.venv/bin/python tools/health.py` → JSON with chrome and workday; add `"rc": RC` (HEALTH). It makes one background request, opens no tab, and never triggers a sign-in or Duo push
4. `.venv/bin/python tools/widget_feed.py --usage <pct> <resetsAt> --health 'HEALTH'` prints the JSON
5. `claude-artifacts:db_get` slug, path `widget/state` → version
6. `claude-artifacts:db_write` op set, path `widget/state`, ifVersion, data = the JSON

## Actions list
Manual items live in `data/widget_actions.json` as `{text, tag, sub, url}`. Tags: LOGIN, CHOOSE, APPROVE, or a date like "DEC 21".
Every manual step for the user gets its direct link in `url` (tapping the row opens it). Remove an item as soon as it's done.
