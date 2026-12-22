import json, time
from playwright.sync_api import sync_playwright
d = json.load(open("data/jds/_index.json")); d = d if isinstance(d, list) else list(d.values())
url = {x["req"]: x["url"] for x in d}[__import__("sys").argv[1]]
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = b.contexts[0].new_page(); pg.goto(url); time.sleep(8)
    btn = pg.locator('button[data-automation-id="label"][aria-label^="Apply"]').first
    btn.scroll_into_view_if_needed(); bb = btn.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2); time.sleep(8)
    print(pg.url); t = pg.inner_text("body"); print(t[t.find("Job Application"):][:300])
