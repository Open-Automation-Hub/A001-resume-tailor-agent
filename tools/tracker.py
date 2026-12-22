"""Local Excel tracker (data/tracker.xlsx). One row per job, keyed by Req ID.

Usage:
  tracker.py init                       create data/tracker.xlsx with the columns (safe if it exists)
  tracker.py show [STATUS]              print rows (optionally only one status)
  tracker.py add '<json>'               add a row: {"Job Title": "...", "Req ID": "R123456", ...}
  tracker.py update <ReqID> '<json>'    update fields on that row
Close the file in Excel before running add/update (Excel locks it).
"""
import datetime as dt
import json
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from config import TRACKER_XLSX

STATUSES = ["New", "Skipped", "Resume ready", "Ready for your Submit", "Submitted", "Interview", "Offer", "Rejected"]
COLUMNS = ["Job Title", "Req ID", "Department", "Location", "Pay", "Hours/wk", "Posted", "Closes", "Status",
           "Skip Reason", "Mode", "Resume File", "Cover Letter", "Applied Date", "Follow-up Date", "Posting URL", "Notes"]
DATES = {"Posted", "Closes", "Applied Date", "Follow-up Date"}


def init():
    if TRACKER_XLSX.exists():
        print("exists:", TRACKER_XLSX, file=sys.stderr)
        return
    TRACKER_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Jobs"
    ws.append(COLUMNS)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2B547E")
    ws.freeze_panes = "A2"
    for col, w in zip("ABCDEFGHIJKLMNOPQ", [40, 10, 28, 10, 18, 9, 11, 11, 20, 24, 12, 40, 8, 12, 12, 40, 50]):
        ws.column_dimensions[col].width = w
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("I2:I2000")
    wb.save(TRACKER_XLSX)
    print("created:", TRACKER_XLSX, file=sys.stderr)


def _open():
    if not TRACKER_XLSX.exists():
        init()
    wb = load_workbook(TRACKER_XLSX)
    ws = wb["Jobs"]
    head = [c.value for c in ws[1]]
    return wb, ws, head


def _val(k, v):
    if k in DATES and isinstance(v, str) and v:
        try:
            return dt.date.fromisoformat(v[:10])
        except ValueError:
            return v
    return v


def _out(v):
    return v.isoformat()[:10] if isinstance(v, (dt.date, dt.datetime)) else v


def rows():
    """All rows as dicts (dates as ISO strings)."""
    _, ws, head = _open()
    return [{h: _out(v) for h, v in zip(head, r) if v not in (None, "")}
            for r in ws.iter_rows(min_row=2, values_only=True) if any(x not in (None, "") for x in r)]


def add(values):
    unknown = set(values) - set(COLUMNS)
    if unknown:
        sys.exit(f"unknown columns: {unknown}")
    wb, ws, head = _open()
    if values.get("Req ID") and any(r.get("Req ID") == values["Req ID"] for r in rows()):
        sys.exit(f"{values['Req ID']} already tracked; use update")
    ws.append([_val(h, values.get(h)) for h in head])
    wb.save(TRACKER_XLSX)
    print("added", values.get("Req ID", values.get("Job Title")))


def update(req_id, values):
    unknown = set(values) - set(COLUMNS)
    if unknown:
        sys.exit(f"unknown columns: {unknown}")
    wb, ws, head = _open()
    ri = head.index("Req ID")
    for row in ws.iter_rows(min_row=2):
        if str(row[ri].value) == req_id:
            for k, v in values.items():
                row[head.index(k)].value = _val(k, v)
            wb.save(TRACKER_XLSX)
            print("updated", req_id)
            return
    sys.exit(f"no row with Req ID {req_id}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    if cmd == "init":
        init()
    elif cmd == "show":
        for r in rows():
            if len(sys.argv) < 3 or r.get("Status") == sys.argv[2]:
                print({k: r[k] for k in ("Req ID", "Job Title", "Status", "Closes") if k in r})
    elif cmd == "add":
        add(json.loads(sys.argv[2]))
    elif cmd == "update":
        update(sys.argv[2], json.loads(sys.argv[3]))
