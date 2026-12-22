"""Create Outlook web DRAFTS (never sends) for application follow-ups, each in Claude's own new tab.

Reads data/followups.json: a list of
  {"name": "First Last", "email": "f.last@example.com", "role": "Admin Assistant (R123456)",
   "files": ["<resume PDF name without .pdf>"], "fit": "One true sentence on why you fit."}
Two jobs with one contact -> role "Role A (R1) and Role B (R2)", two files.
Usage: followup_drafts.py [First Last ...]   (no names = all entries)

After saving, re-reads each draft (real To address via the hover card, signature count, greeting)
and prints a CHECK line. Fix any failed check. Drafts stay in Drafts: the user sends them by hand.
Verify the address first with tools/find_contact.py "First Last" (exactly one EXACT match); never guess f.last@.
"""
import json
import re
import sys
import time
import urllib.parse

from playwright.sync_api import sync_playwright

from config import CDP, FOLLOWUPS, PDF_DIR, profile

P = profile()
SIG = "\n\nBest regards,\n" + "\n".join(P["signature"])


def main(only):
    items = json.loads(FOLLOWUPS.read_text())
    with sync_playwright() as p:
        ctx = p.chromium.connect_over_cdp(CDP).contexts[0]
        for x in ctx.pages:
            if "deeplink/compose" in x.url:
                x.close()  # leftover compose tabs from a failed run (Claude's own)
        for it in items:
            if only and it["name"] not in only:
                continue
            first = it["name"].split()[0]
            two = " and " in it["role"]
            body = (f"Hi {first},\n\nI recently applied for the {it['role']} position{'s' if two else ''} through Workday "
                    f"and wanted to briefly introduce myself. I'm {P['name']}, a {P['program']} student at {P['school']}. "
                    f"{it['fit']} {P['availability_line']}\n\nMy resume is attached. Thank you for your time and consideration.{SIG}")
            subj = f"Application follow-up: {'two applications' if two else it['role'].split(' (')[0]} – {P['name']}"
            q = urllib.parse.urlencode({"subject": subj, "body": body}, quote_via=urllib.parse.quote)
            pg = ctx.new_page()
            pg.goto("https://outlook.cloud.microsoft/mail/deeplink/compose?" + q)
            pg.wait_for_selector('div[role="textbox"]', timeout=60000)
            time.sleep(4)
            to = pg.locator('div[aria-label="To"][contenteditable="true"]').first
            to.click()
            pg.keyboard.type(it["email"], delay=40)
            time.sleep(4)
            pg.keyboard.press("Enter")
            time.sleep(2)
            pg.get_by_role("tab", name="Insert").click()
            time.sleep(1)
            pg.get_by_role("button", name="Attach file").first.click()
            time.sleep(1)
            with pg.expect_file_chooser(timeout=15000) as fc:
                pg.get_by_text("Browse this computer").first.click()
            fc.value.set_files([str(PDF_DIR / f"{f}.pdf") for f in it["files"]])
            time.sleep(10)
            # Re-read check: real address, one signature, right greeting
            pg.locator('[aria-label="To"] [data-lpc-hover-target-id]').first.hover()
            time.sleep(5)
            addr = sorted(set(re.findall(r"[\w.+-]+@[\w.-]+\.\w+", pg.inner_text("body"))) - {P["email"]})
            pg.mouse.move(5, 5)
            time.sleep(1)
            txt = pg.locator('div[role="textbox"]').first.inner_text()
            ok = it["email"] in addr and txt.count("Best regards") == 1 and txt.startswith("Hi " + first)
            print(f"{it['name']}: saved={'Draft saved' in pg.inner_text('body')} CHECK {'OK' if ok else 'FAILED'} "
                  f"addr={addr} signatures={txt.count('Best regards')}")
            pg.close()


if __name__ == "__main__":
    main(sys.argv[1:])
