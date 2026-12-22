"""Look up a person in your school's Outlook directory before drafting. Usage: find_contact.py "First Last"
Opens a scratch compose in Claude's own tab, types the name, prints the directory suggestions
(name | address), then discards the scratch draft. Use the exact match; if none or several, ask the user."""
import sys, time
from playwright.sync_api import sync_playwright
name = sys.argv[1]
with sync_playwright() as p:
    ctx = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0]
    pg = ctx.new_page(); pg.goto("https://outlook.cloud.microsoft/mail/deeplink/compose")
    pg.wait_for_selector('div[role="textbox"]', timeout=60000); time.sleep(4)
    to = pg.locator('div[aria-label="To"][contenteditable="true"]').first
    if not to.count(): to = pg.get_by_label("To", exact=True).first
    to.click(); pg.keyboard.type(name); time.sleep(5)
    opts = pg.locator('[role="option"]')
    first, last = name.split()[0].lower(), name.split()[-1].lower()
    for i in range(min(opts.count(), 8)):
        t = opts.nth(i).inner_text().replace("\n", " | ")
        exact = f"{last}, {first}" in t.lower() or name.lower() in t.lower().split(" | ")[1:2]
        print(("EXACT " if exact else "      ") + t[:150])
    for _ in range(len(name) + 2): pg.keyboard.press("Backspace")
    pg.keyboard.press("Escape"); time.sleep(1)
    d = pg.get_by_role("button", name="Discard")
    if d.count():
        d.first.click(); time.sleep(2)
        ok = pg.get_by_role("button", name="OK")
        if ok.count(): ok.first.click()
    time.sleep(2); pg.close()
