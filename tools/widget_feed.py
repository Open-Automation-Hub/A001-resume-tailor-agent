"""Build the widget's data document from the Excel tracker + data/widget_actions.json. Prints JSON.

Usage: widget_feed.py [--usage PCT RESETS_AT_ISO] [--health '<json>']
--health takes tools/health.py output plus {"rc": "<remoteControlState>"} and adds red-bar alerts.
Claude sends the printed JSON with db_write (op "set", path "widget/state") to the user's widget artifact
(slug in profile/profile.json -> widget_artifact_slug). Usage numbers come from Claude Code's get_usage.

Actions = manual items in data/widget_actions.json ({text, tag, sub, url}; tag LOGIN|CHOOSE|APPROVE|"DEC 21")
          + one "Approve & submit" per job at status "Ready for your Submit".
"""
import datetime as dt
import json
import sys

import tracker
from config import ACTIONS, workday_home

QUEUE_STATUSES = {"Ready for your Submit": 0, "Resume ready": 1, "New": 2}
STEP = {"Ready for your Submit": "on Review: approve", "Resume ready": None, "New": "resume to build"}


WORKDAY_HOME = workday_home()


def alerts(h):
    """Red-bar items for the widget from tools/health.py output + {"rc": remoteControlState}."""
    out = []
    if not h.get("chrome", True):
        out.append({"text": "Automation Chrome is closed", "sub": "Ask Claude: start the automation Chrome"})
    elif h.get("workday") == "signed_out":
        out.append({"text": "Workday sign-in needed", "sub": "Sign in, then send check", "url": WORKDAY_HOME})
    rc = h.get("rc")
    if rc and rc not in ("on", "unknown"):
        out.append({"text": "Remote Control " + ("reconnecting" if rc == "connecting" else "is off"),
                    "sub": "Turn it on in the Claude app, Code session sidebar"})
    return out


def main():
    rows = [d for d in tracker.rows()
            if d.get("Status") in QUEUE_STATUSES and not str(d.get("Notes") or "").startswith("Weak fit")]
    rows.sort(key=lambda d: (QUEUE_STATUSES[d["Status"]], d.get("Closes") or "9999", d.get("Posted") or ""))
    queue = [{
        "req": d.get("Req ID"),
        "role": str(d.get("Job Title") or "").replace("University Recreation ", ""),
        "org": str(d.get("Department") or "").replace("University Recreation", "Campus Rec")[:40],
        "closes": (d.get("Closes") or "")[:10] or None,
        "step": STEP[d["Status"]],
    } for d in rows[:5]]
    actions = json.loads(ACTIONS.read_text()) if ACTIONS.exists() else []
    actions += [{"text": str(d["Job Title"]).replace("University Recreation ", ""), "tag": "APPROVE", "sub": "On Review page"}
                for d in rows if d["Status"] == "Ready for your Submit"]
    doc = {"queue": queue, "actions": actions,
           "updatedAt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    if "--usage" in sys.argv:
        i = sys.argv.index("--usage")
        doc["usage"] = {"pct": int(sys.argv[i + 1]), "resetsAt": sys.argv[i + 2], "label": "5-hour limit"}
    if "--mode" in sys.argv:
        doc["mode"] = sys.argv[sys.argv.index("--mode") + 1]  # live | paused
    if "--job-check" in sys.argv:
        i = sys.argv.index("--job-check")
        doc["lastJobCheck"] = {"at": sys.argv[i + 1], "result": sys.argv[i + 2]}
    if "--health" in sys.argv:
        h = json.loads(sys.argv[sys.argv.index("--health") + 1])
        doc["health"] = h
        doc["alerts"] = alerts(h)
    print(json.dumps(doc, ensure_ascii=False))


if __name__ == "__main__":
    main()
