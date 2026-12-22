"""List Outlook Drafts (subject + recipients) in Claude's own tab."""
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = b.contexts[0].new_page(); pg.goto("https://outlook.cloud.microsoft/mail/drafts"); time.sleep(10)
    seen = []
    for _ in range(8):
        items = pg.locator('[role="option"]')
        for i in range(items.count()):
            t = (items.nth(i).get_attribute("aria-label") or items.nth(i).inner_text()).replace("\n", " | ")[:120]
            if t not in seen: seen.append(t)
        bb = items.first.bounding_box(); pg.mouse.move(bb["x"]+50, bb["y"]+20); pg.mouse.wheel(0, 600); time.sleep(1.5)
    for i, t in enumerate(seen): print(i, t)
    pg.close()
