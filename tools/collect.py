"""Stage 1 — Collect student jobs on your campus from Workday into data/jds/ and print a compact summary.

Saves each posting on your campus (profile campus) as data/jds/<ReqID>.md (URL + full text) and writes
data/jds/_index.json (one record per job). Skips Req IDs already saved unless --refresh.
Prints one line per job. Never prints page dumps.
"""
import json
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

from config import CDP, JDS, profile, workday_jobs_url

LIST_URL = workday_jobs_url()
CAMPUS = profile().get("campus", "")  # empty = every campus
REFRESH = "--refresh" in sys.argv


def field(txt, label):
    m = re.search(rf"\n{re.escape(label)}\n(?:{re.escape(label)}\n)?\s*\n?\s*(.+)", txt)
    return m.group(1).strip() if m else ""


def load_list(pg):
    pg.goto(LIST_URL)
    pg.wait_for_timeout(5000)
    last = -1
    for _ in range(15):  # scroll until the count stops growing
        n = pg.locator("text=/R\\d{6}\\s+\\|/").count()
        if n == last:
            break
        last = n
        pg.mouse.wheel(0, 20000)
        pg.wait_for_timeout(1200)
    lines = pg.inner_text("body").splitlines()
    jobs = []
    for i, l in enumerate(lines):
        m = re.match(r"(R\d{6})\s+\|\s+Posting Date: (\S+)\s+\|\s+(.*?)(\s+\|.*)?$", l.strip())
        if m:
            jobs.append({"req": m.group(1), "title": lines[i - 1].strip(), "posted": m.group(2), "location": m.group(3)})
    return jobs


def main():
    JDS.mkdir(parents=True, exist_ok=True)
    idx_path = JDS / "_index.json"
    index = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        pg = next(x for c in b.contexts for x in c.pages if "myworkday" in x.url)
        pg.set_default_timeout(20000)
        jobs = load_list(pg)
        local = [j for j in jobs if CAMPUS in j["location"]]
        print(f"found {len(jobs)} student jobs, {len(local)} in {CAMPUS or 'all campuses'}")
        for j in local:
            f = JDS / f"{j['req']}.md"
            if f.exists() and not REFRESH:
                print("cached", j["req"], j["title"])
                continue
            pg.goto(LIST_URL)
            pg.wait_for_timeout(4000)
            loc = pg.get_by_text(j["title"], exact=True)
            for _ in range(8):
                if loc.count():
                    break
                pg.mouse.wheel(0, 6000)
                pg.wait_for_timeout(1000)
            try:
                loc.first.click()
                pg.wait_for_timeout(3500)
                txt = pg.inner_text("body")
            except Exception as e:
                print("FAIL", j["req"], j["title"], type(e).__name__)
                continue
            rec = dict(j, url=pg.url,
                       pay=(re.search(r"Pay Range:\s*\n*\s*([^\n]+)", txt) or [None, ""])[1].strip(),
                       closes=field(txt, "Posting End Date"),
                       time_type=field(txt, "Time Type"),
                       job_family=field(txt, "Job Family"),
                       org=field(txt, "Supervisory Organization"))
            f.write_text(f"# {j['title']} ({j['req']})\n\nURL: {pg.url}\n\n```\n{txt}\n```\n")
            index[j["req"]] = rec
            idx_path.write_text(json.dumps(index, indent=1))
            print("saved", j["req"], "|", j["title"], "|", rec["pay"], "|", rec["closes"])
        # drop jobs no longer posted from the "open" view
        open_reqs = {j["req"] for j in local}
        for r, rec in index.items():
            rec["open"] = r in open_reqs
        idx_path.write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
