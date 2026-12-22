"""End-of-run health check. Run it every time a job check is all set (see /running-job-pipeline).
Usage: .venv/bin/python tools/end_check.py [ReqID ...]   (the Req IDs touched this run; none = rows dated today)
Checks the local side: sign-in, tracker rows, resume files, specs, gap notes, no-contact rule,
open actions and the last-job-check file. Prints one line per check, then ALL GOOD or the issues.
Outlook, live-mode and widget checks are done by Claude with its own tools (the skill's checklist)."""
import datetime as dt, json, subprocess, sys

from config import ACTIONS, DATA, DOCX_DIR, GAP_NOTES, PDF_DIR, ROOT, SPECS
import tracker

PY = sys.executable
issues, lines = [], []


def ok(cond, label, bad):
    lines.append(("✅ " if cond else "❌ ") + label)
    if not cond:
        issues.append(bad)


def run(*args):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True).stdout


# 1. Sign-in and automation Chrome
h = json.loads(run("tools/health.py").strip() or "{}")
ok(h.get("chrome") is True, "Automation Chrome running", "Automation Chrome is closed")
ok(h.get("workday") == "ok", "Workday signed in", f"Workday sign-in: {h.get('workday')}")

# 2. Tracker rows
rows = {r["Req ID"]: r for r in tracker.rows() if r.get("Req ID")}
today = dt.date.today().isoformat()
reqs = sys.argv[1:] or [r for r, d in rows.items() if today in (str(d.get("Applied Date")), str(d.get("Posted")))]
for r in reqs:
    d = rows.get(r)
    if not d:
        ok(False, f"{r} in tracker", f"{r} missing from the tracker")
        continue
    st = d.get("Status")
    if st == "Submitted":
        miss = [k for k in ("Applied Date", "Follow-up Date", "Resume File") if not d.get(k)]
        ok(not miss, f"{r} Submitted with dates and resume", f"{r} Submitted but missing {', '.join(miss)}")
        if d.get("Applied Date") and d.get("Follow-up Date"):
            gap = (dt.date.fromisoformat(str(d["Follow-up Date"])[:10]) - dt.date.fromisoformat(str(d["Applied Date"])[:10])).days
            ok(gap == 10, f"{r} follow-up date = applied + 10 days", f"{r} follow-up date is +{gap} days, not +10")
        name = str(d.get("Resume File") or "").removesuffix(".pdf")
        ok((PDF_DIR / f"{name}.pdf").exists(), f"{r} resume PDF saved", f"{r} resume PDF missing")
        ok((DOCX_DIR / f"{name}.docx").exists(), f"{r} resume DOCX saved", f"{r} resume DOCX missing")
        ok((SPECS / f"{r}.json").exists(), f"{r} spec saved", f"{r} spec missing")
        ok((GAP_NOTES / f"{r}.md").exists(), f"{r} gap notes saved", f"{r} gap notes missing")
        nc = run("tools/no_contact.py", r).strip()
        lines.append(f"ℹ️ {r} follow-up: " + ("no draft (posting forbids contact)" if nc.startswith("NO_CONTACT") else "draft expected in Drafts"))
    elif st == "Skipped":
        ok(bool(d.get("Skip Reason")), f"{r} Skipped with reason", f"{r} Skipped without a Skip Reason")
    elif st == "New" and "Weak fit" in str(d.get("Notes") or ""):
        lines.append(f"ℹ️ {r} waits for the user's apply/skip choice")
    else:
        lines.append(f"ℹ️ {r} status: {st}")

# 3. Open actions and last job check
acts = json.loads(ACTIONS.read_text() or "[]") if ACTIONS.exists() else []
lines.append(f"ℹ️ Open actions for the user: {len(acts)}")
lj = DATA / "last_job_check.json"
if lj.exists():
    at = json.loads(lj.read_text()).get("at", "")
    age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(at.replace("Z", "+00:00"))).total_seconds() / 60
    ok(age < 90, f"Last job check saved ({int(age)} min ago)", f"last_job_check.json is {int(age)} min old")
else:
    ok(False, "Last job check saved", "data/last_job_check.json missing")

print("\n".join(lines))
print("ALL GOOD" if not issues else "ISSUES:\n- " + "\n- ".join(issues))
